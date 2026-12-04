import json
from pathlib import Path
O = Path(__file__).resolve().parent.parent
author = {"463": dict(s=0.9859, ex=0.7980, b="固定权重年度再平衡", bs=0.8665, bex=0.7329), "100": dict(s=0.5908, ex=0.4932, b="13 ETF 等权", bs=0.4758, bex=0.3669),
          "504": dict(s=0.7432, ex=0.5218, b="SPY", bs=0.6428, bex=0.5437), "323": dict(s=0.1828, ex=0.1318, b="USO 买入持有", bs=0.0349, bex=-0.0156)}
main = {"463": "strategy_lag2_cost3.5", "100": "strategy_cost5", "504": "strategy_cost3", "323": "tail_gate_cost10"}
pool = {"463": "same_pool_EW_monthly_cost3.5", "100": "same_pool_EW13_cost5", "504": "same_pool_EW3_cost3", "323": "static_matched_USO_exposure_cost10"}
L = ["# 4 个策略的独立复现对照表（超额 Sharpe 一律扣 Ken French 日度 RF；2026-09-30 之后用 BIL）", "",
     "| 策略 | 作者文件头 Sharpe / 超额 | 我重跑作者代码 | 我的独立实现 Sharpe / 超额 | 作者基准(Sharpe/超额) | 我的同池等权 / SPY 超额 | 对同池等权差 [95%CI] | 对 SPY 差 | IS→OOS 超额(策略 / 同池) |", "|---|---|---|---|---|---|---|---|---|"]
for s in author:
    r = json.load(open(O / f"results_{s}.json")); f = r["series"][main[s]]; pl = r["series"][pool[s]]
    spy = [k for k in r["series"] if k.startswith("SPY_bh") and k.endswith(main[s].rsplit("_cost", 1)[1])][0]
    t = r["tests_default_cost"]; kp = [k for k in t if k.startswith("vs_") and ("same_pool" in k or "matched" in k)][0]; ks = [k for k in t if "SPY" in k][0]
    a = author[s]
    L.append(f"| {s} | {a['s']:.3f} / {a['ex']:.3f} | 完全一致（见 repo_copy/run_{s}.log） | {f['full']['sharpe']:.3f} / {f['full']['sharpe_ex']:.3f} | {a['b']}：{a['bs']:.3f} / {a['bex']:.3f} | "
             f"{pl['full']['sharpe_ex']:.3f} / {r['series'][spy]['full']['sharpe_ex']:.3f} | {t[kp]['diff']:+.3f} {t[kp]['ci95']} (p={t[kp]['p_one_sided']}) | {t[ks]['diff']:+.3f} | "
             f"{f['is']['sharpe_ex']:.2f}→{f['oos']['sharpe_ex']:.2f} / {pl['is']['sharpe_ex']:.2f}→{pl['oos']['sharpe_ex']:.2f} |")
L += ["", "## 成本敏感性：策略超额 Sharpe − 同池基准（相同成本）", "", "| 策略 | 成本档(bp 单边) → 差 |", "|---|---|"]
for s in author:
    r = json.load(open(O / f"results_{s}.json")); L.append(f"| {s} | " + "； ".join(f"{c}bp: {v['diff']:+.3f}" for c, v in r["cost_sensitivity_vs_pool"].items()) + " |")
(O / "table_4_strategies.md").write_text("\n".join(L) + "\n"); print("\n".join(L))

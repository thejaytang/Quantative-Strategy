"""Writes examples/power_table.md: years of daily data needed (one-sided alpha=5% Bonferroni over N trials)."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from qredo import stats as S
Ns = [1, 20, 68, 540, 3140]
L = ["# 需要多少年数据（单边 5%，Bonferroni 按 N 次试验）\n", "z 临界值：" + "，".join(f"N={n}: {S.bonferroni_z(n):.2f}" for n in Ns) + "\n"]
for pw in (0.5, 0.8):
    L.append(f"\n## 功效 {int(pw*100)}%{'（= redo_plan §0 的 (z/SR)² 口径）' if pw == 0.5 else '（更现实：真有效时 80% 能测出来）'}\n")
    L.append("| 真实超额 Sharpe | " + " | ".join(f"N={n}" for n in Ns) + " |")
    L.append("|---|" + "---|" * len(Ns))
    for sr in (0.3, 0.4, 0.5, 0.6, 0.8, 1.0):
        L.append(f"| {sr} | " + " | ".join(f"{S.required_years(sr, n, 0.05, pw):.1f}" for n in Ns) + " |")
L.append("\n零技能下 N 次试验的期望最大超额 Sharpe（年化，Bailey–López de Prado）：\n")
L.append("| 样本年数 | " + " | ".join(f"N={n}" for n in Ns) + " |\n|---|" + "---|" * len(Ns))
for y in (5, 10, 15, 20):
    T = y * 252
    L.append(f"| {y} | " + " | ".join(f"{S.expected_max_sr_pp(n, 1/(T-1))*252**0.5:.2f}" for n in Ns) + " |")
open(os.path.join(ROOT, "examples", "power_table.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L))

# 538 — 538_mirror_descent_algorithms_for_risk_budge.py

- 文件：`/workspace/quant_repo_staging/Quantative-Strategy/strategies/538_mirror_descent_algorithms_for_risk_budge.py`（只读审阅，未运行）
- 风险等级：**中**
- 结论：**降级：没有跑赢自己的等权基准**
- 作者公布的数字：全样本 Sharpe 1.079（excess 0.949）；同池月度等权基准 1.130（excess 1.014）。README 中排名第二。

## 逐项检查（行号对应上述文件）

- **跑输基准**：第 18–19 行：策略 Sharpe 低于基准（1.079 < 1.130），CAGR 也更低（9.9% < 11.7%）。第 382–384 行基准是同池 SPY/QQQ/TLT/GLD 月度等权。
- **事后选资产**：第 6、13 行：SPY、QQQ、TLT、GLD 是事后选择的资产，QQQ 在 2009–2025 年表现极强。
- **回顾性 OOS**：第 9 行：作者自认没有冻结规格的记录。
- **前视 / 成本**：第 10–11 行：t+1 收盘成交，5bp，没有问题。
- **README 口径**：README 只列策略 Sharpe 1.079，不列基准，读者容易误以为有效。

## 建议修复（只是建议，未改仓库）

1. README 加基准列和“相对基准”列。
2. 结论改为“风险预算镜像下降不优于 1/N”。

## 未覆盖项
- 我没有运行该文件。除 148 和 543 外（见 `../repro/`），数字都取自文件头的 RESULTS。
- 数据快照（data_cache）不在仓库里，复跑结果依赖 Yahoo 当前的复权序列。

# 130 — 130_ml_risk_budget_allocation.py

- 文件：`/workspace/quant_repo_staging/Quantative-Strategy/strategies/130_ml_risk_budget_allocation.py`（只读审阅，未运行）
- 风险等级：**低（偏差）/ 中（结论）**
- 结论：**可信，超额很小**
- 作者公布的数字：全样本 Sharpe 0.800，基准 0.743；CAGR 5.9%，低于基准的 6.4%。

## 逐项检查（行号对应上述文件）

- **标签成熟度**：第 116–118 行：标签 = 未来 21 日开盘波动率，maturity = t+22 开盘；第 141 行训练只用 label_date ≤ signal。没有泄漏。
- **随机种子**：config random_state=130（第 24 行），可复现。
- **度量**：第 203–214 行：原始 Sharpe，低波动策略被抬高。
- **成本**：第 10 行：5bp，没有滑点；换手 24.8。

## 建议修复（只是建议，未改仓库）

1. 改报 excess Sharpe，并加滑点。

## 未覆盖项
- 我没有运行该文件。除 148 和 543 外（见 `../repro/`），数字都取自文件头的 RESULTS。
- 数据快照（data_cache）不在仓库里，复跑结果依赖 Yahoo 当前的复权序列。

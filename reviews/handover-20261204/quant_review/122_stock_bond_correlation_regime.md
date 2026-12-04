# 122 — 122_stock_bond_correlation_regime.py

- 文件：`/workspace/quant_repo_staging/Quantative-Strategy/strategies/122_stock_bond_correlation_regime.py`（只读审阅，未运行）
- 风险等级：**中**
- 结论：**可信但无显著超额：相对 60/40 只多 0.03 Sharpe**
- 作者公布的数字：全样本 Sharpe 1.010（静态 60/40 为 0.978）；IS 1.078，OOS 0.863。

## 逐项检查（行号对应上述文件）

- **超额不显著**：第 18–19 行：Sharpe 差 0.03，17 年样本下 Sharpe 标准误约 0.25，远在噪声范围内。
- **前视**：第 110–133 行：第 123 行 correlation.shift() 取上月末，月初开盘成交，正确。
- **复权**：第 12 行：auto_adjust=False，用 Adj Close/Close 比率调整开盘价，处理正确。
- **成本**：第 10 行：5bp，没有滑点，ETF 可接受。
- **度量**：第 184 行：原始 Sharpe，没有扣无风险利率；组合中有 BIL 仓位时原始 Sharpe 偏高。
- **参数**：第 14 行写的是 1 组参数，但阈值 0 和 126 日窗口来自论文，属于沿用文献参数（文献层面的多重检验）。

## 建议修复（只是建议，未改仓库）

1. 报告与 60/40 的 Sharpe 差及 bootstrap 置信区间。
2. 改报 excess Sharpe。

## 未覆盖项
- 我没有运行该文件。除 148 和 543 外（见 `../repro/`），数字都取自文件头的 RESULTS。
- 数据快照（data_cache）不在仓库里，复跑结果依赖 Yahoo 当前的复权序列。

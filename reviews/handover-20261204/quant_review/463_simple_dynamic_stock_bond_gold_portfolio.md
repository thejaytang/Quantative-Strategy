# 463 — 463_simple_dynamic_stock_bond_gold_portfolio.py

- 文件：`/workspace/quant_repo_staging/Quantative-Strategy/strategies/463_simple_dynamic_stock_bond_gold_portfolio.py`（只读审阅，未运行）
- 风险等级：**中**
- 结论：**部分可信：原始 Sharpe 夸大了优势；超额口径下只领先 0.065**
- 作者公布的数字：全样本原始 Sharpe 0.986（README 第 5 名），excess 0.798；基准 0.867 / excess 0.733；CAGR 6.9%，低于基准的 8.4%。

## 逐项检查（行号对应上述文件）

- **原始与超额 Sharpe 口径**：第 18–19 行：低波动策略（7% vol）在 2007–2025 年 BIL 平均约 1.3% 的环境下，原始 Sharpe 比 excess 高 0.19。README 表引用的是原始值。
- **参数来自论文，OOS 与论文样本重叠**：第 9 行作者自认。
- **事后选资产**：第 13 行：SPY、AGG、GLD；GLD 在样本期表现强。
- **前视 / 成本**：第 10–11 行：月末出信号，t+1 收盘成交，3.5bp，没有问题。

## 建议修复（只是建议，未改仓库）

1. README 改报 excess Sharpe。
2. 加入 bootstrap 检验 Sharpe 差。

## 未覆盖项
- 我没有运行该文件。除 148 和 543 外（见 `../repro/`），数字都取自文件头的 RESULTS。
- 数据快照（data_cache）不在仓库里，复跑结果依赖 Yahoo 当前的复权序列。

# 504 — 504_exploratory_mean_variance_with_jumps_an.py

- 文件：`/workspace/quant_repo_staging/Quantative-Strategy/strategies/504_exploratory_mean_variance_with_jumps_an.py`（只读审阅，未运行）
- 风险等级：**中**
- 结论：**降级：原始 Sharpe 领先，换成超额 Sharpe 后反而落后**
- 作者公布的数字：原始 Sharpe 0.743 对 SPY 0.643；excess Sharpe 0.522 对 SPY 0.544。

## 逐项检查（行号对应上述文件）

- **口径翻转**：第 18–19 行：低波动（7.8%）策略在 2005–2025 年的原始 Sharpe 被现金收益抬高；扣除 ^IRX 后跑输 SPY。
- **参数**：第 14 行：9 组参数（8 组敏感性只跑 IS）。
- **前视**：第 11 行：DFF 有滞后，t+1 收盘成交，没有问题。

## 建议修复（只是建议，未改仓库）

1. README 改报 excess Sharpe，结论改为“不优于 SPY”。

## 未覆盖项
- 我没有运行该文件。除 148 和 543 外（见 `../repro/`），数字都取自文件头的 RESULTS。
- 数据快照（data_cache）不在仓库里，复跑结果依赖 Yahoo 当前的复权序列。

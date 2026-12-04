# 336 — 336_saoftrl_novel_adaptive_algorithmic.py

- 文件：`/workspace/quant_repo_staging/Quantative-Strategy/strategies/336_saoftrl_novel_adaptive_algorithmic.py`（只读审阅，未运行）
- 风险等级：**高**
- 结论：**降级：样本太短，参数用 IS Sharpe 选出，且大幅跑输 SPY**
- 作者公布的数字：全样本 Sharpe 0.983；SPY 买入持有 1.325；样本只有 2023-04 到 2026-10（约 3.6 年）。

## 逐项检查（行号对应上述文件）

- **样本过短**：第 8 行：回测只有约 3.6 年，Sharpe 标准误约 0.55，无法做任何推断。
- **在 IS 上调参**：第 9 行：学习率按 IS 扣费后 Sharpe 从 4 档中选出（第 14 行写的是 4）；IS 本身只有 21 个月。
- **跑输基准**：第 18–19 行：0.98 < 1.33，CAGR 11.5% < 20.2%。
- **成本**：第 10 行：5bp，没有滑点。

## 建议修复（只是建议，未改仓库）

1. 数据起点前移到 2007 年（7 只 ETF 都有历史），重跑。
2. 在扩展样本上重新做 walk-forward 学习率选择。

## 未覆盖项
- 我没有运行该文件。除 148 和 543 外（见 `../repro/`），数字都取自文件头的 RESULTS。
- 数据快照（data_cache）不在仓库里，复跑结果依赖 Yahoo 当前的复权序列。

# 391 — 391_evolutionary_factor_searching_for_sparse.py

- 文件：`/workspace/quant_repo_staging/Quantative-Strategy/strategies/391_evolutionary_factor_searching_for_sparse.py`（只读审阅，未运行）
- 风险等级：**高**
- 结论：**降级：OOS 结果受 2025 年确定的股票池和因子搜索的选择偏差双重污染**
- 作者公布的数字：全样本 Sharpe 0.990（SPY 0.901）；IS 0.612，OOS 1.518（2023–2025）。

## 逐项检查（行号对应上述文件）

- **股票池前视（OOS 内）**：第 24 行：US50 取自 arXiv:2507.17211v1（2025 年 7 月）附录表 6，第 13 行作者自认存在幸存者偏差。名单在 2025 年确定，而 OOS 是 2023–2025，等于用 OOS 末期的名单去回测 OOS。OOS 1.52 正好落在超大盘股行情期，与此高度相关。
- **因子搜索的多重检验**：第 14 行：Parameter combinations tried: 544。第 244–305 行的进化搜索在每个拟合点评估数百个候选因子，并按 RankIC 选最优。搜索本身是滚动做的、不跨期，但 IS Sharpe 0.61 低于 SPY，说明搜索在 IS 期并没有产生超额。
- **标签时序**：第 212 行 holding_returns = shift(-lag-1)/shift(-lag)；第 246–247 行 end=close_position−lag，训练行最晚到 p−lag−1，对应标签用到 close p。逐行核对后没有泄漏。
- **成本**：第 10 行：10bp。换手 38.6×/年（来自 RESULTS），成本年化约 3.9%，已计入；对超大盘股合理。
- **度量**：第 417 行 metrics：同时给出原始 Sharpe 和 sharpe_excess（BIL）。

## 建议修复（只是建议，未改仓库）

1. 股票池按时点构建，至少用 2018 年底的指数成分作为 OOS 的冻结名单。
2. 报告 IS 期相对等权 US50 的超额；对 544 次搜索做 deflated Sharpe 或 White Reality Check。
3. OOS 结论在修正前不应引用。

## 未覆盖项
- 我没有运行该文件。除 148 和 543 外（见 `../repro/`），数字都取自文件头的 RESULTS。
- 数据快照（data_cache）不在仓库里，复跑结果依赖 Yahoo 当前的复权序列。

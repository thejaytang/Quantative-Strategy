# 304 — 304_unintended_consequences_rebalancing.py

- 文件：`/workspace/quant_repo_staging/Quantative-Strategy/strategies/304_unintended_consequences_rebalancing.py`（只读审阅，未运行）
- 风险等级：**中**
- 结论：**部分可信：超额很小，而且对成本敏感；OOS 只有 19 个月**
- 作者公布的数字：全样本 Sharpe 0.817，恒定权重基准 0.785；换手 218.7，基准 23.0。

## 逐项检查（行号对应上述文件）

- **成本敏感**：第 10 行：每边只有 2bp，没有滑点。多出的换手约 196（约 10×/年）；每边再加 3bp，年化约损失 0.3% 以上，而 CAGR 优势只有 0.7%。
- **OOS 过短**：第 9 行：OOS 为 2025-04 到 2026-10。
- **前视**：第 11 行：t 收盘出信号，t+1 开盘成交，持有到 t+2 开盘。第 255 行的 shift(-1) 用于持有期收益，经核对是正确的。

## 建议修复（只是建议，未改仓库）

1. 做 5bp 和 10bp 成本的敏感性测试。

## 未覆盖项
- 我没有运行该文件。除 148 和 543 外（见 `../repro/`），数字都取自文件头的 RESULTS。
- 数据快照（data_cache）不在仓库里，复跑结果依赖 Yahoo 当前的复权序列。

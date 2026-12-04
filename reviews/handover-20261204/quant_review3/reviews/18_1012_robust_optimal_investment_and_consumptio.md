# 1012_robust_optimal_investment_and_consumptio

- 排名：pending 中按文件头全样本 Sharpe（原始）排第 18（已排除 catalog 已覆盖的 30 个同名策略）。
- 结论：**CONCERN**（实现层 PASS）。建议：**作废**。
- 一句话：领先 0.03，IS/OOS 方向相反。

## 声明数字（取自 backtest_results.md 的 RESULTS_JSON）

| 项 | 原始 Sharpe | 超额 Sharpe | 基准超额 Sharpe | 超额领先 | IS 超额 | OOS 超额 | 基准 OOS 超额 | 年化波动 | CAGR | MDD | 样本 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 值 | 1.017 | 0.888 | 0.854 | 0.034 | 0.764 | 1.067 | 0.673 | 0.096 | 0.097 | -0.147 | 2010-01-04–2025-12-31（16.0 年） |

基准：Equal-weight risk ETFs, same monthly execution。参数组：6。原始−超额：0.129。

## 机械检查

- 日志存在 True；日志 sha256 与 backtest_results 一致 True；RESULTS_JSON 与日志一致 True；仓库 strategy.py 与运行目录副本逐字节相同 True。
- 前视模式 grep（负向 shift / bfill 或 backfill / center=True / now()；now() 均只用于记录抓取时间）：0 / 0 / 0 / 1 处。
- 审查：无任何审查文件；README 写明“无独立非作者审查”。论文 arXiv 2407。

## 人工审阅

1. **前视泄漏**：逐行检查信号与成交函数：估计窗口止于信号日收盘，成交在信号日后至少 1 个交易日的开盘；全文件无负向 shift、center 窗口；datetime.now 只用于记录抓取时间。未发现前视。
2. **幸存者偏差 / 事后选池**：SPY、TLT、GLD。
3. **基准是否合适**：同池等权（合适）；领先 +0.034；IS 落后 0.27，OOS 领先 0.39。
4. **无风险利率口径**：普通 Sharpe 用零利率、超额用 BIL；原始 1.017 对超额 0.888。
5. **成本假设**：3+2 bp；换手字段是全期合计（50.6，约 3.2/年）。
6. **样本长度**：16 年。
7. **参数是否被调过**：6 组。
8. **声明数字与代码是否对得上**：日志哈希、RESULTS_JSON 与代码副本一致；本轮没有重跑（只重跑了 5 个声明最强的）。

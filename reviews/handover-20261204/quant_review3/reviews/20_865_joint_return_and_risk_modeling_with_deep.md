# 865_joint_return_and_risk_modeling_with_deep

- 排名：pending 中按文件头全样本 Sharpe（原始）排第 20（已排除 catalog 已覆盖的 30 个同名策略）。
- 结论：**FAIL**（实现层 PASS）。建议：**作废**。
- 一句话：落后自带的同池等权 0.23；标题数字来自赢家股池。

## 声明数字（取自 backtest_results.md 的 RESULTS_JSON）

| 项 | 原始 Sharpe | 超额 Sharpe | 基准超额 Sharpe | 超额领先 | IS 超额 | OOS 超额 | 基准 OOS 超额 | 年化波动 | CAGR | MDD | 样本 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 值 | 1.001 | 0.946 | 1.175 | -0.230 | 1.462 | 0.653 | — | 0.258 | 0.252 | -0.350 | 2016-01-05–2024-01-31（8.1 年） |

基准：Same-universe monthly equal weight。参数组：4。原始−超额：0.055。

## 机械检查

- 日志存在 True；日志 sha256 与 backtest_results 一致 True；RESULTS_JSON 与日志一致 True；仓库 strategy.py 与运行目录副本逐字节相同 True。
- 前视模式 grep（负向 shift / bfill 或 backfill / center=True / now()；now() 均只用于记录抓取时间）：0 / 0 / 0 / 1 处。
- 审查：只有作者自审（REVIEW_codex_self.md）；README 写明“无独立非作者审查”。论文 arXiv 2603。

## 人工审阅

1. **前视泄漏**：逐行检查信号与成交函数：估计窗口止于信号日收盘，成交在信号日后至少 1 个交易日的开盘；全文件无负向 shift、center 窗口；datetime.now 只用于记录抓取时间。未发现前视。（标签 anchors+lag+horizon ≤ 信号日，已核对。）
2. **幸存者偏差 / 事后选池**：**AAPL、MSFT、GOOGL、AMZN、TSLA、NVDA、META 等 10 只事后赢家**。
3. **基准是否合适**：作者自己的同池月度等权超额 1.175，策略 0.946，**落后 0.23**。标题 Sharpe 1.00 完全靠选股池。
4. **无风险利率口径**：BIL。
5. **成本假设**：5+5 bp；换手 13.5/年。
6. **样本长度**：8.1 年（2016–2024）。
7. **参数是否被调过**：4 组；IS 变体 1.46–1.73，默认 1.46 是最低。
8. **声明数字与代码是否对得上**：日志哈希、RESULTS_JSON 与代码副本一致；本轮没有重跑（只重跑了 5 个声明最强的）。

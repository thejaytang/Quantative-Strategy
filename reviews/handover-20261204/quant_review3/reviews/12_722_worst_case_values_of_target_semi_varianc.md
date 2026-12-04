# 722_worst_case_values_of_target_semi_varianc

- 排名：pending 中按文件头全样本 Sharpe（原始）排第 12（已排除 catalog 已覆盖的 30 个同名策略）。
- 结论：**CONCERN**（实现层 PASS）。建议：**作废**。
- 一句话：落后同池等权。

## 声明数字（取自 backtest_results.md 的 RESULTS_JSON）

| 项 | 原始 Sharpe | 超额 Sharpe | 基准超额 Sharpe | 超额领先 | IS 超额 | OOS 超额 | 基准 OOS 超额 | 年化波动 | CAGR | MDD | 样本 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 值 | 1.043 | 0.895 | 0.943 | -0.049 | 1.157 | 0.738 | 0.950 | 0.089 | 0.093 | -0.234 | 2011-01-03–2025-12-31（15.0 年） |

基准：monthly_equal_weight。参数组：7。原始−超额：0.149。

## 机械检查

- 日志存在 True；日志 sha256 与 backtest_results 一致 True；RESULTS_JSON 与日志一致 True；仓库 strategy.py 与运行目录副本逐字节相同 True。
- 前视模式 grep（负向 shift / bfill 或 backfill / center=True / now()；now() 均只用于记录抓取时间）：0 / 0 / 0 / 1 处。
- 审查：只有作者自审（REVIEW_codex_self.md）；README 写明“无独立非作者审查”。论文 arXiv 2410。

## 人工审阅

1. **前视泄漏**：逐行检查信号与成交函数：估计窗口止于信号日收盘，成交在信号日后至少 1 个交易日的开盘；全文件无负向 shift、center 窗口；datetime.now 只用于记录抓取时间。未发现前视。
2. **幸存者偏差 / 事后选池**：SPY、QQQ、TLT、GLD。
3. **基准是否合适**：同池月度等权；**落后 0.049**；OOS 落后 0.21。
4. **无风险利率口径**：^IRX 计息、BIL 算超额；原始 1.043 对超额 0.895。
5. **成本假设**：2+3 bp。
6. **样本长度**：15 年。
7. **参数是否被调过**：7 组。
8. **声明数字与代码是否对得上**：日志哈希、RESULTS_JSON 与代码副本一致；本轮没有重跑（只重跑了 5 个声明最强的）。

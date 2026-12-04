# 1001_value_at_risk_based_portfolio_insurance

- 选样：剩余 pending（排除 catalog 同名 30 个和第三轮 30 个）按“超额 Sharpe − 自带基准超额 Sharpe”排序入选；本轮序号 24。
- 结论：**CONCERN**（实现层 PASS）。建议：**作废**。
- 一句话：样本内落后 CPPI，领先 0.03 来自 OOS。

## 声明数字（取自 backtest_results.md 的 RESULTS_JSON）

| 项 | 原始 Sharpe | 超额 Sharpe | 基准超额 Sharpe | 超额领先 | IS 超额 | OOS 超额 | 基准 IS 超额 | 基准 OOS 超额 | 年化波动 | CAGR | MDD | 样本 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 值 | 0.652 | 0.430 | 0.398 | 0.033 | 0.298 | 0.580 | — | — | 0.054 | 0.035 | -0.100 | 2008-01-02–2025-12-31（18.0 年） |

基准：CPPI（日志字段：无）。参数组：4。原始−超额：0.222。换手字段（作者口径）：0.821。

## 机械检查

- 日志存在 True；日志 sha256 与 backtest_results 一致 True；RESULTS_JSON 与日志一致 True；仓库 strategy.py 与运行目录副本逐字节相同 True。
- 前视模式 grep（负向 shift / bfill 或 backfill / center=True / now()；now() 只用于记录抓取时间）：0 / 0 / 0 / 1 处。
- 审查：无任何审查文件；README 写明“无独立非作者审查”。论文 arXiv 2305。

## 人工审阅

1. **前视泄漏**：mech grep：负向 shift / bfill / center 窗口 0 处；README 与日志 LOOK_AHEAD_CHECK 行声明“信号日收盘、之后开盘成交”并做了 IS 前缀一致性重放。本轮**没有逐行读这个文件的代码**，只核对了配置与日志。未见前视迹象。
2. **幸存者偏差 / 事后选池**：SPY + 现金。
3. **基准是否合适**：CPPI（合适的同类基准）。**IS 落后 CPPI**（0.298 对 0.339），领先全来自 OOS。
4. **无风险利率口径**：现金按 DGS3MO（2 日发布滞后），Sharpe 用 BIL；原始 0.65 对超额 0.43（波动 5%）。
5. **成本假设**：2+3 bp。
6. **样本长度 / IS–OOS**：18 年，OOS 2019 起。
7. **参数是否被调过**：4 组，平坦。
8. **声明数字与代码是否对得上**：日志哈希、RESULTS_JSON 与代码副本一致；本轮没有重跑（只重跑了 5 个声明最强的）。

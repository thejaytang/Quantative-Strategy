# 600_market_based_variance_of_market_portfoli

- 选样：剩余 pending（排除 catalog 同名 30 个和第三轮 30 个）按“超额 Sharpe − 自带基准超额 Sharpe”排序入选；本轮序号 13。
- 结论：**CONCERN**（实现层 PASS）。建议：**作废**。
- 一句话：领先来自含 2008 年的样本内，OOS 落后 SPY。

## 声明数字（取自 backtest_results.md 的 RESULTS_JSON）

| 项 | 原始 Sharpe | 超额 Sharpe | 基准超额 Sharpe | 超额领先 | IS 超额 | OOS 超额 | 基准 IS 超额 | 基准 OOS 超额 | 年化波动 | CAGR | MDD | 样本 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 值 | 0.739 | 0.621 | 0.566 | 0.056 | 0.548 | 0.686 | — | 0.734 | 0.113 | 0.080 | -0.216 | 2008-01-02–2026-10-30（18.8 年） |

基准：SPY（日志字段：SPY）。参数组：7。原始−超额：0.117。换手字段（作者口径）：2.665。

## 机械检查

- 日志存在 True；日志 sha256 与 backtest_results 一致 True；RESULTS_JSON 与日志一致 True；仓库 strategy.py 与运行目录副本逐字节相同 True。
- 前视模式 grep（负向 shift / bfill 或 backfill / center=True / now()；now() 只用于记录抓取时间）：0 / 0 / 0 / 1 处。
- 审查：只有作者自审（REVIEW_codex_self.md）；README 写明“无独立非作者审查”。论文 arXiv 2510。

## 人工审阅

1. **前视泄漏**：mech grep：负向 shift / bfill / center 窗口 0 处；README 与日志 LOOK_AHEAD_CHECK 行声明“信号日收盘、之后开盘成交”并做了 IS 前缀一致性重放。本轮**没有逐行读这个文件的代码**，只核对了配置与日志。未见前视迹象。
2. **幸存者偏差 / 事后选池**：SPY/BIL + 9 只行业 ETF（只用作信号），选池偏差小。
3. **基准是否合适**：SPY 买入持有；策略波动 11% 对 SPY 20%。IS 领先 0.13，**OOS 落后 0.05**。
4. **无风险利率口径**：BIL。
5. **成本假设**：2+3 bp，换手 2.7/年。
6. **样本长度 / IS–OOS**：18.8 年，IS 2008–2016（含 2008 危机，利好防守型），OOS 2017 起。
7. **参数是否被调过**：7 组，平坦（0.52–0.57）。
8. **声明数字与代码是否对得上**：日志哈希、RESULTS_JSON 与代码副本一致；本轮没有重跑（只重跑了 5 个声明最强的）。

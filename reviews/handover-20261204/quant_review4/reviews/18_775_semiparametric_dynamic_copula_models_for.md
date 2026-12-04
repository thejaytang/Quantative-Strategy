# 775_semiparametric_dynamic_copula_models_for

- 选样：剩余 pending（排除 catalog 同名 30 个和第三轮 30 个）按“超额 Sharpe − 自带基准超额 Sharpe”排序入选；本轮序号 18。
- 结论：**CONCERN**（实现层 PASS）。建议：**作废**。
- 一句话：领先 0.045，OOS 只有 18 个月；换手字段口径错误。

## 声明数字（取自 backtest_results.md 的 RESULTS_JSON）

| 项 | 原始 Sharpe | 超额 Sharpe | 基准超额 Sharpe | 超额领先 | IS 超额 | OOS 超额 | 基准 IS 超额 | 基准 OOS 超额 | 年化波动 | CAGR | MDD | 样本 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 值 | 0.591 | 0.439 | 0.394 | 0.045 | 0.383 | 0.836 | 0.339 | 0.776 | 0.176 | 0.092 | -0.356 | 2019-06-03–2026-10-30（7.4 年） |

基准：同池等权（日志字段：monthly_equal_weight）。参数组：5。原始−超额：0.152。换手字段（作者口径）：16.216。

## 机械检查

- 日志存在 True；日志 sha256 与 backtest_results 一致 True；RESULTS_JSON 与日志一致 True；仓库 strategy.py 与运行目录副本逐字节相同 True。
- 前视模式 grep（负向 shift / bfill 或 backfill / center=True / now()；now() 只用于记录抓取时间）：0 / 0 / 0 / 1 处。
- 审查：只有作者自审（REVIEW_codex_self.md）；README 写明“无独立非作者审查”。论文 arXiv 2504。

## 人工审阅

1. **前视泄漏**：mech grep：负向 shift / bfill / center 窗口 0 处；README 与日志 LOOK_AHEAD_CHECK 行声明“信号日收盘、之后开盘成交”并做了 IS 前缀一致性重放。本轮**没有逐行读这个文件的代码**，只核对了配置与日志。未见前视迹象。
2. **幸存者偏差 / 事后选池**：SPY/INDA/EWH 三只，事后选定。
3. **基准是否合适**：同池等权；IS +0.04，OOS +0.06。
4. **无风险利率口径**：BIL。
5. **成本假设**：5+5 bp；**换手字段口径不一**：IS 13.7、OOS 2.5、全期 16.2（全期合计）。IS 年换手约 2.5 才合理，标题字段不可比。
6. **样本长度 / IS–OOS**：7.4 年，OOS 只有 18 个月。
7. **参数是否被调过**：5 组；样本协方差变体 IS 0.301 低于默认 0.383，copula 有一定贡献。
8. **声明数字与代码是否对得上**：日志哈希、RESULTS_JSON 与代码副本一致；本轮没有重跑（只重跑了 5 个声明最强的）。

# 962_mean_variance_dynamic_portfolio_allocati

- 选样：剩余 pending（排除 catalog 同名 30 个和第三轮 30 个）按“超额 Sharpe − 自带基准超额 Sharpe”排序入选；本轮序号 19。
- 结论：**CONCERN**（实现层 PASS）。建议：**作废**。
- 一句话：对自家消融只多 0.04；成本翻倍反而更好，信号像噪声。

## 声明数字（取自 backtest_results.md 的 RESULTS_JSON）

| 项 | 原始 Sharpe | 超额 Sharpe | 基准超额 Sharpe | 超额领先 | IS 超额 | OOS 超额 | 基准 IS 超额 | 基准 OOS 超额 | 年化波动 | CAGR | MDD | 样本 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 值 | 0.557 | 0.456 | 0.412 | 0.044 | 0.421 | 0.494 | 0.407 | 0.418 | 0.117 | 0.060 | -0.195 | 2009-01-02–2025-12-31（17.0 年） |

基准：作者消融（单期均值–方差）（日志字段：sequential_single_period_mean_variance）。参数组：7。原始−超额：0.101。换手字段（作者口径）：7.433。

## 机械检查

- 日志存在 True；日志 sha256 与 backtest_results 一致 True；RESULTS_JSON 与日志一致 True；仓库 strategy.py 与运行目录副本逐字节相同 True。
- 前视模式 grep（负向 shift / bfill 或 backfill / center=True / now()；now() 只用于记录抓取时间）：0 / 0 / 0 / 1 处。
- 审查：只有作者自审（REVIEW_codex_self.md）；README 写明“无独立非作者审查”。论文 arXiv 2305。

## 人工审阅

1. **前视泄漏**：mech grep：负向 shift / bfill / center 窗口 0 处；README 与日志 LOOK_AHEAD_CHECK 行声明“信号日收盘、之后开盘成交”并做了 IS 前缀一致性重放。本轮**没有逐行读这个文件的代码**，只核对了配置与日志。未见前视迹象。
2. **幸存者偏差 / 事后选池**：SPY/IWM/TLT/GLD/BIL，固定的存续 ETF 池，事后选定（README 已披露）；对 ETF 池而言偏差较小，但同池基准也共享这一偏差。
3. **基准是否合适**：作者的“逐期单期均值–方差”消融，不是等权；领先 0.04。
4. **无风险利率口径**：BIL。
5. **成本假设**：2+3 bp，换手 7.4/年。
6. **样本长度 / IS–OOS**：17 年，OOS 2018 起。
7. **参数是否被调过**：7 组；**成本翻倍的变体 IS 0.461 反而高于默认 0.421**——成本模型改变了交易路径，说明结果对执行细节很敏感，是噪声信号。
8. **声明数字与代码是否对得上**：日志哈希、RESULTS_JSON 与代码副本一致；本轮没有重跑（只重跑了 5 个声明最强的）。

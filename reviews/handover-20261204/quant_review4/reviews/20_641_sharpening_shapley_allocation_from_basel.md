# 641_sharpening_shapley_allocation_from_basel

- 选样：剩余 pending（排除 catalog 同名 30 个和第三轮 30 个）按“超额 Sharpe − 自带基准超额 Sharpe”排序入选；本轮序号 20。
- 结论：**CONCERN**（实现层 PASS）。建议：**作废**。
- 一句话：论文的 Shapley 分配不如朴素逆 ES；IS→OOS 下降 40%。

## 声明数字（取自 backtest_results.md 的 RESULTS_JSON）

| 项 | 原始 Sharpe | 超额 Sharpe | 基准超额 Sharpe | 超额领先 | IS 超额 | OOS 超额 | 基准 IS 超额 | 基准 OOS 超额 | 年化波动 | CAGR | MDD | 样本 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 值 | 0.786 | 0.594 | 0.550 | 0.044 | 0.789 | 0.470 | — | — | 0.071 | 0.054 | -0.198 | 2010-01-04–2026-10-30（16.8 年） |

基准：同池等权（日志字段：无）。参数组：7。原始−超额：0.192。换手字段（作者口径）：0.724。

## 机械检查

- 日志存在 True；日志 sha256 与 backtest_results 一致 True；RESULTS_JSON 与日志一致 True；仓库 strategy.py 与运行目录副本逐字节相同 True。
- 前视模式 grep（负向 shift / bfill 或 backfill / center=True / now()；now() 只用于记录抓取时间）：0 / 0 / 0 / 1 处。
- 审查：只有作者自审（REVIEW_codex_self.md）；README 写明“无独立非作者审查”。论文 arXiv 2511。

## 人工审阅

1. **前视泄漏**：mech grep：负向 shift / bfill / center 窗口 0 处；README 与日志 LOOK_AHEAD_CHECK 行声明“信号日收盘、之后开盘成交”并做了 IS 前缀一致性重放。本轮**没有逐行读这个文件的代码**，只核对了配置与日志。未见前视迹象。
2. **幸存者偏差 / 事后选池**：8 只多资产 ETF，固定的存续 ETF 池，事后选定（README 已披露）；对 ETF 池而言偏差较小，但同池基准也共享这一偏差。
3. **基准是否合适**：同池等权（0.550）；只给全样本。
4. **无风险利率口径**：BIL；原始 0.79 对超额 0.59（低波动 7%）。
5. **成本假设**：3+5 bp，换手 0.7/年。
6. **样本长度 / IS–OOS**：16.8 年，**IS 0.789 → OOS 0.470**。
7. **参数是否被调过**：7 组；lookback 294 IS 0.847 高于默认；**更简单的“逆单资产 ES”变体 IS 0.814 高于默认 Shapley 0.789**，论文核心无贡献。
8. **声明数字与代码是否对得上**：日志哈希、RESULTS_JSON 与代码副本一致；本轮没有重跑（只重跑了 5 个声明最强的）。

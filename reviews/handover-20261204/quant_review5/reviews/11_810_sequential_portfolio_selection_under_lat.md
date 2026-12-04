# 810_sequential_portfolio_selection_under_lat

- 状态：PENDING（作者自审）。选样：strategies/ 中前几轮未逐个深审或复现的 110 个（排除 69 个 INVALID 和 18 个已审），按文件头全样本超额 Sharpe 排序，本轮第 11 名。
- 结论：**FAIL**。建议：**作废**。
- 一句话：对同池周度等权全样本 +0.006，IS 落后 −0.08；年化换手约 1.0。

## 声明数字（文件头 Key numbers）

| 项目 | 值 |
|---|---|
| 样本 | 2010-01-04 至 2025-12-31（16.0 年），IS/OOS 分界见下 |
| 全样本 Sharpe（原始 / 超额） | 0.892 / 0.784 |
| 自带基准超额 Sharpe / 领先 | 0.781 / +0.003 |
| IS / OOS 超额 Sharpe | 0.824 / 0.763 |
| 年化波动（策略 / 基准） | 0.114 / 0.103 |
| CAGR / MDD | 0.100 / -0.256 |
| 参数组（文件头 / 日志） | 空 / 5 |
| 论文 | arXiv 2501.06701 |

## 重跑与独立对比（本轮）

- 作者代码重跑（逐字节副本，2026-12-04）：全样本 Sharpe 与文件头差 0.0e+00。
- 独立对比（`repro/uniform30.json`，Ken French RF；同池月度等权按作者默认单边摩擦计费）：

| 口径 | 策略 | 同池等权 | 差 | SPY |
|---|---|---|---|---|
| 全样本超额 Sharpe | 0.772 | 0.766 | +0.006 | 0.770 |
| IS | 0.821 | 0.903 | -0.082 | — |
| OOS | 0.743 | 0.659 | +0.084 | 0.762 |

- 对同池等权：差 +0.006，95% CI [-0.11, 0.137]，单边 p=0.457；对 SPY：差 +0.002，CI [-0.378, 0.368]。DSR(N=3140)=0.315。

## 审阅（8 项）

1. **前视**：信号截至 t 收盘，下一交易日开盘成交。代码中负向 shift / bfill / center 窗口 / iloc[t+1] 命中 0 处。未发现前视。
2. **选池**：The fixed, ex-post selection of surviving ETFs excludes delisted ETFs and can introduce survivorship and asset-selection bias. The strategy uses the configured tickers throughout.
3. **基准**：自带基准同池周度等权，合理。
4. **无风险利率**：超额 Sharpe 用 BIL 日收益（作者）；本轮用 Ken French 日度 RF 复算，差异 ≤0.03。文件头/README 首页表仍以原始 Sharpe 为主（原始−超额 0.11）。
5. **成本**：The base simulation models a 2 bps fee plus 3 bps of slippage as a flat 5 bps charge on the absolute notional of every buy and sell. The rebalance solves for af… 年化换手约 1.01（全期 16.16 ÷ 年数）。
6. **参数调优**：参数组 空（日志 5）。IS 变体最高为 radius x0.75=0.835，默认 0.824；默认不是最高，未见按 IS 结果挑默认值。
7. **声明与代码一致性**：重跑数字与文件头一致（Sharpe 差 0.0e+00）。 文件头参数组为空但日志打印了组数：声明不完整。
8. **其他**：样本 16.0 年；IS/OOS 对等权领先 -0.082 → +0.084（方向翻转）。论文 arXiv 2501.06701，OOS 全部或大部分早于发表，属回顾性检验。
   - 文件头“Parameter combinations tried”为空，日志写 5 组。
   - 成本翻倍变体 IS 从 0.824 降到 0.742。

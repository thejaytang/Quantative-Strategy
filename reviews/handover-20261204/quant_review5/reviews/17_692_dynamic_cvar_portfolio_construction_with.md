# 692_dynamic_cvar_portfolio_construction_with

- 状态：PENDING（作者自审）。选样：strategies/ 中前几轮未逐个深审或复现的 110 个（排除 69 个 INVALID 和 18 个已审），按文件头全样本超额 Sharpe 排序，本轮第 17 名。
- 结论：**FAIL**。建议：**作废**。
- 一句话：对 9 行业等权 +0.004，OOS −0.07；论文 2023-01 发表后 2.9 年落后等权 −0.37；12 组参数，faster_vol 变体优于默认。

## 声明数字（文件头 Key numbers）

| 项目 | 值 |
|---|---|
| 样本 | 2009-01-02 至 2025-12-31（17.0 年），IS/OOS 分界见下 |
| 全样本 Sharpe（原始 / 超额） | 0.835 / 0.749 |
| 自带基准超额 Sharpe / 领先 | 0.790 / -0.041 |
| IS / OOS 超额 Sharpe | 1.046 / 0.497 |
| 年化波动（策略 / 基准） | 0.140 / 0.179 |
| CAGR / MDD | 0.113 / -0.302 |
| 参数组（文件头 / 日志） | 12 / 12 |
| 论文 | arXiv 2301.07318 |

## 重跑与独立对比（本轮）

- 作者代码重跑（逐字节副本，2026-12-04）：全样本 Sharpe 与文件头差 0.0e+00。
- 独立对比（`repro/uniform30.json`，Ken French RF；同池月度等权按作者默认单边摩擦计费）：

| 口径 | 策略 | 同池等权 | 差 | SPY |
|---|---|---|---|---|
| 全样本超额 Sharpe | 0.742 | 0.737 | +0.004 | 0.785 |
| IS | 1.054 | 0.933 | +0.121 | — |
| OOS | 0.476 | 0.544 | -0.068 | 0.641 |

- 对同池等权：差 +0.004，95% CI [-0.201, 0.199]，单边 p=0.4885；对 SPY：差 -0.044，CI [-0.28, 0.19]。DSR(N=3140)=0.3041。
- 论文发表后（2023-02-01 至 2025-12-31，2.9 年）：策略 0.254，等权 0.624，差 -0.369，CI [-1.047, 0.163]。

## 审阅（8 项）

1. **前视**：信号截至 t 收盘，下一交易日开盘成交。代码中负向 shift / bfill / center 窗口 / iloc[t+1] 命中 0 处。未发现前视。
2. **选池**：The universe is fixed to the original nine 1998 Select Sector SPDR sector ETFs. The README identifies survivor and fund-family selection bias and explains that the strategy avoids backfilling today's stock constituent li
3. **基准**：自带基准 SPY。
4. **无风险利率**：超额 Sharpe 用 BIL 日收益（作者）；本轮用 Ken French 日度 RF 复算，差异 ≤0.03。文件头/README 首页表仍以原始 Sharpe 为主（原始−超额 0.09）。
5. **成本**：The default charges 2 bps commission and 3 bps modeled slippage, totaling 5 bps on each simulated buy or sell notional. At the open, the rebalance reserves and … 年化换手约 0.20（全期 3.39 ÷ 年数）。
6. **参数调优**：参数组 12（日志 12）。IS 变体最高为 ROBUSTNESS faster_volatility=1.095，默认 1.046；默认不是最高，未见按 IS 结果挑默认值。
7. **声明与代码一致性**：重跑数字与文件头一致（Sharpe 差 0.0e+00）。
8. **其他**：样本 17.0 年；IS/OOS 对等权领先 +0.121 → -0.068（方向翻转）。论文 arXiv 2301.07318，有部分发表后样本。

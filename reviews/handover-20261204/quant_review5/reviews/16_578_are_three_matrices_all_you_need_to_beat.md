# 578_are_three_matrices_all_you_need_to_beat

- 状态：PENDING（作者自审）。选样：strategies/ 中前几轮未逐个深审或复现的 110 个（排除 69 个 INVALID 和 18 个已审），按文件头全样本超额 Sharpe 排序，本轮第 16 名。
- 结论：**FAIL**。建议：**作废**。
- 一句话：对 9 行业等权 +0.003，OOS −0.09；与 579 同论文。

## 声明数字（文件头 Key numbers）

| 项目 | 值 |
|---|---|
| 样本 | 2013-01-02 至 2026-07-31（13.6 年），IS/OOS 分界见下 |
| 全样本 Sharpe（原始 / 超额） | 0.893 / 0.761 |
| 自带基准超额 Sharpe / 领先 | 0.808 / -0.048 |
| IS / OOS 超额 Sharpe | 0.907 / 0.431 |
| 年化波动（策略 / 基准） | 0.123 / 0.168 |
| CAGR / MDD | 0.107 / -0.185 |
| 参数组（文件头 / 日志） | 6 / 6 |
| 论文 | arXiv 2607.27461 |

## 重跑与独立对比（本轮）

- 作者代码重跑（逐字节副本，2026-12-04）：全样本 Sharpe 与文件头差 0.0e+00。
- 独立对比（`repro/uniform30.json`，Ken French RF；同池月度等权按作者默认单边摩擦计费）：

| 口径 | 策略 | 同池等权 | 差 | SPY |
|---|---|---|---|---|
| 全样本超额 Sharpe | 0.748 | 0.745 | +0.003 | 0.807 |
| IS | 0.897 | 0.860 | +0.037 | — |
| OOS | 0.411 | 0.496 | -0.085 | 0.501 |

- 对同池等权：差 +0.003，95% CI [-0.347, 0.302]，单边 p=0.4995；对 SPY：差 -0.059，CI [-0.396, 0.247]。DSR(N=3140)=0.2079。

## 审阅（8 项）

1. **前视**：信号截至 t 收盘，下一交易日开盘成交。代码中负向 shift / bfill / center 窗口 / iloc[t+1] 命中 0 处。未发现前视。
2. **选池**：The universe is a fixed set of nine Select Sector SPDR funds launched before the backtest. The design assumes continued availability of those funds, omits later sector funds, and uses a historical vendor snapshot subject
3. **基准**：自带基准 SPY。
4. **无风险利率**：超额 Sharpe 用 BIL 日收益（作者）；本轮用 Ken French 日度 RF 复算，差异 ≤0.03。文件头/README 首页表仍以原始 Sharpe 为主（原始−超额 0.13）。
5. **成本**：The default models 3 bps commission and 2 bps flat slippage on the absolute opening notional of each buy and sell. Both charges are reserved during sizing and d… 年化换手约 0.52（全期 7.02 ÷ 年数）。
6. **参数调优**：参数组 6（日志 6）。IS 变体最高为 return_147_sessions=0.945，默认 0.907；默认不是最高，未见按 IS 结果挑默认值。
7. **声明与代码一致性**：重跑数字与文件头一致（Sharpe 差 0.0e+00）。
8. **其他**：样本 13.6 年；IS/OOS 对等权领先 +0.037 → -0.085（方向翻转）。论文 arXiv 2607.27461，OOS 全部或大部分早于发表，属回顾性检验。

# 579_are_three_matrices_all_you_need_to_beat

- 状态：PENDING（作者自审）。选样：strategies/ 中前几轮未逐个深审或复现的 110 个（排除 69 个 INVALID 和 18 个已审），按文件头全样本超额 Sharpe 排序，本轮第 6 名。
- 结论：**FAIL**。建议：**作废**。
- 一句话：OOS（2025–2026-07，19 个月）对同池等权 −0.60；样本只有 6.4 年；作者自己的 momentum 变体 IS 优于默认。

## 声明数字（文件头 Key numbers）

| 项目 | 值 |
|---|---|
| 样本 | 2020-03-02 至 2026-07-31（6.4 年），IS/OOS 分界见下 |
| 全样本 Sharpe（原始 / 超额） | 1.036 / 0.832 |
| 自带基准超额 Sharpe / 领先 | 0.747 / +0.085 |
| IS / OOS 超额 Sharpe | 0.982 / 0.261 |
| 年化波动（策略 / 基准） | 0.133 / 0.202 |
| CAGR / MDD | 0.138 / -0.120 |
| 参数组（文件头 / 日志） | 4 / 4 |
| 论文 | arXiv 2607.27461 |

## 重跑与独立对比（本轮）

- 作者代码重跑（逐字节副本，2026-12-04）：全样本 Sharpe 与文件头差 2.0e-07。
- 独立对比（`repro/uniform30.json`，Ken French RF；同池月度等权按作者默认单边摩擦计费）：

| 口径 | 策略 | 同池等权 | 差 | SPY |
|---|---|---|---|---|
| 全样本超额 Sharpe | 0.818 | 0.663 | +0.155 | 0.743 |
| IS | 0.978 | 0.641 | +0.337 | — |
| OOS | 0.207 | 0.806 | -0.599 | 0.772 |

- 对同池等权：差 +0.155，95% CI [-0.392, 0.634]，单边 p=0.2845；对 SPY：差 +0.075，CI [-0.477, 0.526]。DSR(N=3140)=0.0671。

## 审阅（8 项）

1. **前视**：信号截至 t 收盘，下一交易日开盘成交。代码中负向 shift / bfill / center 窗口 / iloc[t+1] 命中 0 处。未发现前视。
2. **选池**：The backtest uses the fixed list of 11 sector ETFs that the README identifies as the 2018 Select Sector SPDR lineup. The loader requires valid historical prices for all configured tickers. The analysis uses fund-level hi
3. **基准**：自带基准 SPY；与 11 个行业 ETF + BIL 防守的策略不同类，应比同池等权。
4. **无风险利率**：超额 Sharpe 用 BIL 日收益（作者）；本轮用 Ken French 日度 RF 复算，差异 ≤0.03。文件头/README 首页表仍以原始 Sharpe 为主（原始−超额 0.20）。
5. **成本**：The official run applies 3 bps of trading cost and 2 bps of modeled slippage to absolute traded notional on each buy or sell. The combined 5 bps is included in … 年化换手约 1.08（全期 6.89 ÷ 年数）。
6. **参数调优**：参数组 4（日志 4）。IS 变体最高为 ROBUSTNESS_IS momentum_sessions=147=1.012，默认 0.982；默认不是最高，未见按 IS 结果挑默认值。
7. **声明与代码一致性**：重跑数字与文件头一致（Sharpe 差 2.0e-07）。
8. **其他**：样本 6.4 年；IS/OOS 对等权领先 +0.337 → -0.599（方向翻转）。论文 arXiv 2607.27461，OOS 全部或大部分早于发表，属回顾性检验。
   - 578 与 579 是同一篇论文（arXiv 2607.27461）的两种实现，应合并计入试验数。
   - 年化换手约 1.1，单边 5 bp。

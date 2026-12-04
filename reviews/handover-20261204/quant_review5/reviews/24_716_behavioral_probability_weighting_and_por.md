# 716_behavioral_probability_weighting_and_por

- 状态：PENDING（作者自审）。选样：strategies/ 中前几轮未逐个深审或复现的 110 个（排除 69 个 INVALID 和 18 个已审），按文件头全样本超额 Sharpe 排序，本轮第 24 名。
- 结论：**FAIL**。建议：**作废**。
- 一句话：对 9 行业等权 −0.04，对 SPY −0.12；IS 1.30 → OOS 0.46；14 组参数。

## 声明数字（文件头 Key numbers）

| 项目 | 值 |
|---|---|
| 样本 | 2012-01-03 至 2025-12-31（14.0 年），IS/OOS 分界见下 |
| 全样本 Sharpe（原始 / 超额） | 0.821 / 0.718 |
| 自带基准超额 Sharpe / 领先 | 0.721 / -0.003 |
| IS / OOS 超额 Sharpe | 1.301 / 0.459 |
| 年化波动（策略 / 基准） | 0.139 / 0.162 |
| CAGR / MDD | 0.110 / -0.308 |
| 参数组（文件头 / 日志） | 14 / 14 |
| 论文 | arXiv 2507.04208 |

## 重跑与独立对比（本轮）

- 作者代码重跑（逐字节副本，2026-12-04）：全样本 Sharpe 与文件头差 0.0e+00。
- 独立对比（`repro/uniform30.json`，Ken French RF；同池月度等权按作者默认单边摩擦计费）：

| 口径 | 策略 | 同池等权 | 差 | SPY |
|---|---|---|---|---|
| 全样本超额 Sharpe | 0.707 | 0.745 | -0.037 | 0.822 |
| IS | 1.310 | 1.220 | +0.090 | — |
| OOS | 0.439 | 0.544 | -0.105 | 0.641 |

- 对同池等权：差 -0.037，95% CI [-0.312, 0.224]，单边 p=0.6235；对 SPY：差 -0.115，CI [-0.403, 0.174]。DSR(N=3140)=0.1778。

## 审阅（8 项）

1. **前视**：信号截至 t 收盘，下一交易日开盘成交。代码中负向 shift / bfill / center 窗口 / iloc[t+1] 命中 0 处。未发现前视。
2. **选池**：The README identifies the universe as the nine original Select Sector SPDR ETFs, launched before warm-up and held fixed across the study. This avoids retrospectively applying today's DJIA membership. Issuer and US large-
3. **基准**：自带基准 DIA（30 只道指股），与行业 ETF 池不匹配。
4. **无风险利率**：超额 Sharpe 用 BIL 日收益（作者）；本轮用 Ken French 日度 RF 复算，差异 ≤0.03。文件头/README 首页表仍以原始 Sharpe 为主（原始−超额 0.10）。
5. **成本**：Default per-side charges are 2 bps of fees plus 3 bps of modeled fixed slippage, totaling 5 bps on the sum of absolute buy and sell notionals at each opening re… 年化换手约 0.09（全期 1.28 ÷ 年数）。
6. **参数调优**：参数组 14（日志 14）。IS 变体最高为 distortion_blend_0.65=1.303，默认 1.301；默认不是最高，未见按 IS 结果挑默认值。
7. **声明与代码一致性**：重跑数字与文件头一致（Sharpe 差 0.0e+00）。
8. **其他**：样本 14.0 年；IS/OOS 对等权领先 +0.090 → -0.105（方向翻转）。论文 arXiv 2507.04208，OOS 全部或大部分早于发表，属回顾性检验。

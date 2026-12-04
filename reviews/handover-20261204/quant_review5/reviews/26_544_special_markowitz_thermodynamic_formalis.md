# 544_special_markowitz_thermodynamic_formalis

> † 标签说明（同步包版）：原仓库表中标为已收录的条目，本包一律按 PENDING 处理（仅作者自审、无独立审查）；本文件不使用任何其他状态标签。

- 状态：PENDING†（作者自审）。选样：strategies/ 中前几轮未逐个深审或复现的 110 个（排除 69 个 INVALID 和 18 个已审），按文件头全样本超额 Sharpe 排序，本轮第 26 名。
- 结论：**FAIL**。建议：**降级（旧版已收录 → 标注“跑输同池等权”）**。
- 一句话：跑输自带同池等权（−0.05，IS −0.14）。

## 声明数字（文件头 Key numbers）

| 项目 | 值 |
|---|---|
| 样本 | 2009-01-02 至 2025-12-31（17.0 年），IS/OOS 分界见下 |
| 全样本 Sharpe（原始 / 超额） | 0.764 / 0.694 |
| 自带基准超额 Sharpe / 领先 | 0.730 / -0.037 |
| IS / OOS 超额 Sharpe | 0.788 / 0.603 |
| 年化波动（策略 / 基准） | 0.169 / 0.165 |
| CAGR / MDD | 0.122 / -0.305 |
| 参数组（文件头 / 日志） | 6 / 6 |
| 论文 | 文件内未给 arXiv 号 |

## 重跑与独立对比（本轮）

- 作者代码重跑（逐字节副本，2026-12-04）：全样本 Sharpe 与文件头差 9.1e-08。
- 独立对比（`repro/uniform30.json`，Ken French RF；同池月度等权按作者默认单边摩擦计费）：

| 口径 | 策略 | 同池等权 | 差 | SPY |
|---|---|---|---|---|
| 全样本超额 Sharpe | 0.687 | 0.737 | -0.050 | 0.785 |
| IS | 0.794 | 0.933 | -0.139 | — |
| OOS | 0.585 | 0.544 | +0.040 | 0.641 |

- 对同池等权：差 -0.050，95% CI [-0.184, 0.077]，单边 p=0.7615；对 SPY：差 -0.098，CI [-0.256, 0.055]。DSR(N=3140)=0.2308。

## 审阅（8 项）

1. **前视**：信号截至 t 收盘，下一交易日开盘成交。代码中负向 shift / bfill / center 窗口 / iloc[t+1] 命中 0 处。未发现前视。
2. **选池**：Fixed basket of nine surviving Select Sector SPDR funds, attributed in the README to a January 2007 exchange filing. Later launches such as XLRE and XLC are outside the basket. Missing quotes stop the run. A point-in-tim
3. **基准**：自带基准同池月度等权。
4. **无风险利率**：超额 Sharpe 用 BIL 日收益（作者）；本轮用 Ken French 日度 RF 复算，差异 ≤0.03。文件头/README 首页表仍以原始 Sharpe 为主（原始−超额 0.07）。
5. **成本**：Cost of 2 bps plus modeled slippage of 3 bps. At each fill, 5 bps of the sum of absolute buy and sell notionals at that session's adjusted close is debited from… 年化换手约 0.23（全期 3.84 ÷ 年数）。
6. **参数调优**：参数组 6（日志 6）。日志没有逐项 IS 变体数字。
7. **声明与代码一致性**：重跑数字与文件头一致（Sharpe 差 9.1e-08）。
8. **其他**：样本 17.0 年；IS/OOS 对等权领先 -0.139 → +0.040（方向翻转）。

# 656_risk_budgeting_portfolios_from_simulatio

- 状态：PENDING（作者自审）。选样：strategies/ 中前几轮未逐个深审或复现的 110 个（排除 69 个 INVALID 和 18 个已审），按文件头全样本超额 Sharpe 排序，本轮第 25 名。
- 结论：**FAIL**。建议：**作废**。
- 一句话：领先全在 IS（+0.20），OOS −0.05；论文 2023-02 发表后 2.8 年对等权 +0.02；短窗口变体 IS 0.817 优于默认 0.745；年化换手约 1.0。

## 声明数字（文件头 Key numbers）

| 项目 | 值 |
|---|---|
| 样本 | 2010-01-04 至 2025-12-31（16.0 年），IS/OOS 分界见下 |
| 全样本 Sharpe（原始 / 超额） | 0.847 / 0.706 |
| 自带基准超额 Sharpe / 领先 | 0.630 / +0.076 |
| IS / OOS 超额 Sharpe | 0.745 / 0.689 |
| 年化波动（策略 / 基准） | 0.088 / 0.109 |
| CAGR / MDD | 0.073 / -0.211 |
| 参数组（文件头 / 日志） | 6 / 6 |
| 论文 | arXiv 2302.01196 |

## 重跑与独立对比（本轮）

- 作者代码重跑（逐字节副本，2026-12-04）：全样本 Sharpe 与文件头差 0.0e+00。
- 独立对比（`repro/uniform30.json`，Ken French RF；同池月度等权按作者默认单边摩擦计费）：

| 口径 | 策略 | 同池等权 | 差 | SPY |
|---|---|---|---|---|
| 全样本超额 Sharpe | 0.690 | 0.618 | +0.073 | 0.770 |
| IS | 0.740 | 0.536 | +0.204 | — |
| OOS | 0.665 | 0.710 | -0.045 | 0.762 |

- 对同池等权：差 +0.073，95% CI [-0.154, 0.298]，单边 p=0.2665；对 SPY：差 -0.080，CI [-0.475, 0.288]。DSR(N=3140)=0.2094。
- 论文发表后（2023-03-01 至 2025-12-31，2.8 年）：策略 0.883，等权 0.863，差 +0.020，CI [-0.206, 0.249]。

## 审阅（8 项）

1. **前视**：信号截至 t 收盘，下一交易日开盘成交。代码中负向 shift / bfill / center 窗口 / iloc[t+1] 命中 0 处。未发现前视。
2. **选池**：The fixed ETF universe was selected retrospectively. It excludes liquidated funds and historical alternatives, so the sample is subject to survivorship and selection bias.
3. **基准**：自带基准同池月度等权。
4. **无风险利率**：超额 Sharpe 用 BIL 日收益（作者）；本轮用 Ken French 日度 RF 复算，差异 ≤0.03。文件头/README 首页表仍以原始 Sharpe 为主（原始−超额 0.14）。
5. **成本**：The main model applies 2 bps fees plus 3 bps modeled slippage per buy or sell leg, including initial entry. Both are charged on the opening trade notional as a … 年化换手约 1.01（全期 16.13 ÷ 年数）。
6. **参数调优**：参数组 6（日志 6）。IS 变体最高为 shorter_window=0.817，默认 0.745；默认不是最高，未见按 IS 结果挑默认值。
7. **声明与代码一致性**：重跑数字与文件头一致（Sharpe 差 0.0e+00）。
8. **其他**：样本 16.0 年；IS/OOS 对等权领先 +0.204 → -0.045（方向翻转）。论文 arXiv 2302.01196，有部分发表后样本。

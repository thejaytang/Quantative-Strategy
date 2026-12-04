# 492_optimal_portfolio_construction_a_reinfor

> † 标签说明（同步包版）：原仓库表中标为已收录的条目，本包一律按 PENDING 处理（仅作者自审、无独立审查）；本文件不使用任何其他状态标签。

- 状态：PENDING†（作者自审）。选样：strategies/ 中前几轮未逐个深审或复现的 110 个（排除 69 个 INVALID 和 18 个已审），按文件头全样本超额 Sharpe 排序，本轮第 8 名。
- 结论：**CONCERN**。建议：**降级（旧版已收录 → 标注“无显著超额”，可留作基线）**。
- 一句话：强化学习行业轮动：对同池等权 +0.064（CI [−0.02, 0.15]），IS +0.12 → OOS +0.02；对 SPY −0.02。

## 声明数字（文件头 Key numbers）

| 项目 | 值 |
|---|---|
| 样本 | 2012-01-03 至 2025-08-13（13.6 年），IS/OOS 分界见下 |
| 全样本 Sharpe（原始 / 超额） | 0.899 / 0.808 |
| 自带基准超额 Sharpe / 领先 | 0.746 / +0.062 |
| IS / OOS 超额 Sharpe | 1.153 / 0.556 |
| 年化波动（策略 / 基准） | 0.148 / 0.156 |
| CAGR / MDD | 0.130 / -0.324 |
| 参数组（文件头 / 日志） | 4 / 4 |
| 论文 | 文件内未给 arXiv 号 |

## 重跑与独立对比（本轮）

- 作者代码重跑（逐字节副本，2026-12-04）：全样本 Sharpe 与文件头差 1.2e-07。
- 独立对比（`repro/uniform30.json`，Ken French RF；同池月度等权按作者默认单边摩擦计费）：

| 口径 | 策略 | 同池等权 | 差 | SPY |
|---|---|---|---|---|
| 全样本超额 Sharpe | 0.799 | 0.735 | +0.064 | 0.820 |
| IS | 1.144 | 1.028 | +0.116 | — |
| OOS | 0.548 | 0.534 | +0.015 | 0.633 |

- 对同池等权：差 +0.064，95% CI [-0.016, 0.149]，单边 p=0.0635；对 SPY：差 -0.020，CI [-0.143, 0.108]。DSR(N=3140)=0.2672。

## 审阅（8 项）

1. **前视**：信号截至 t 收盘，下一交易日开盘成交。代码中负向 shift / bfill / center 窗口 / iloc[t+1] 命中 0 处。未发现前视。
2. **选池**：The strategy uses a fixed, retrospectively selected basket of surviving sector ETFs and fixed groups, so survivorship and selection bias remain. Pre-inception prices are left missing. XLRE and XLC enter only after they h
3. **基准**：自带基准为同池等权（作者代码）；我加了“上市满 63 日才入池”的等权，数字接近。
4. **无风险利率**：超额 Sharpe 用 BIL 日收益（作者）；本轮用 Ken French 日度 RF 复算，差异 ≤0.03。文件头/README 首页表仍以原始 Sharpe 为主（原始−超额 0.09）。
5. **成本**：The main strategy and benchmark model 5 bps commission plus 2 bps fixed slippage per side, for 7 bps on actual dollars bought or sold. At each rebalance, includ… 年化换手约 0.04（全期 0.54 ÷ 年数）。
6. **参数调优**：参数组 4（日志 4）。日志没有逐项 IS 变体数字。
7. **声明与代码一致性**：重跑数字与文件头一致（Sharpe 差 1.2e-07）。
8. **其他**：样本 13.6 年；IS/OOS 对等权领先 +0.116 → +0.015。
   - 旧版已收录 策略，README 首页表应加基准列。
   - XLC（2018）与 XLRE（2015）中途入池，作者用资格窗口处理，未见前视。

# 584_asymmetric_nonlinear_return_extrapolatio

- 状态：PENDING（作者自审）。选样：strategies/ 中前几轮未逐个深审或复现的 110 个（排除 69 个 INVALID 和 18 个已审），按文件头全样本超额 Sharpe 排序，本轮第 10 名。
- 结论：**FAIL**。建议：**作废**。
- 一句话：对 60/40（SPY/IEF）IS +0.18、OOS +0.01；作者“线性同斜率”变体 IS 0.967 高于默认 0.958，论文的非线性不对称外推没有贡献；9 组参数。

## 声明数字（文件头 Key numbers）

| 项目 | 值 |
|---|---|
| 样本 | 2008-01-02 至 2025-12-31（18.0 年），IS/OOS 分界见下 |
| 全样本 Sharpe（原始 / 超额） | 0.891 / 0.791 |
| 自带基准超额 Sharpe / 领先 | 0.647 / +0.144 |
| IS / OOS 超额 Sharpe | 0.958 / 0.588 |
| 年化波动（策略 / 基准） | 0.120 / 0.112 |
| CAGR / MDD | 0.105 / -0.230 |
| 参数组（文件头 / 日志） | 9 / 9 |
| 论文 | arXiv 2606.10805 |

## 重跑与独立对比（本轮）

- 作者代码重跑（逐字节副本，2026-12-04）：全样本 Sharpe 与文件头差 1.1e-16。
- 独立对比（`repro/uniform30.json`，Ken French RF；同池月度等权按作者默认单边摩擦计费）：

| 口径 | 策略 | 同池等权 | 差 | SPY |
|---|---|---|---|---|
| 全样本超额 Sharpe | 0.780 | 0.671 | +0.110 | 0.556 |
| IS | 0.960 | 0.776 | +0.184 | — |
| OOS | 0.561 | 0.552 | +0.010 | 0.641 |

- 对同池等权：差 +0.110，95% CI [-0.296, 0.508]，单边 p=0.309；对 SPY：差 +0.224，CI [-0.184, 0.635]。DSR(N=3140)=0.3975。

## 审阅（8 项）

1. **前视**：信号截至 t 收盘，下一交易日开盘成交。代码中负向 shift / bfill / center 窗口 / iloc[t+1] 命中 0 处。未发现前视。
2. **选池**：SPY and IEF form a fixed ETF universe and both had pre-sample prices. The README discloses hindsight selection of liquid ETFs that remained in existence, with residual instrument-selection and survivorship bias.
3. **基准**：自带基准 60/40 SPY/IEF 月度，与策略同池，合理。
4. **无风险利率**：超额 Sharpe 用 BIL 日收益（作者）；本轮用 Ken French 日度 RF 复算，差异 ≤0.03。文件头/README 首页表仍以原始 Sharpe 为主（原始−超额 0.10）。
5. **成本**：Slippage is modelled as a fixed 3 bps surcharge alongside 2 bps of costs. The simulator charges 5 bps of absolute traded notional on each buy or sell in the ope… 年化换手约 0.22（全期 3.98 ÷ 年数）。
6. **参数调优**：参数组 9（日志 9）。IS 变体最高为 saturation=2.0=0.986，默认 0.958；默认不是最高，未见按 IS 结果挑默认值。
7. **声明与代码一致性**：重跑数字与文件头一致（Sharpe 差 1.1e-16）。
8. **其他**：样本 18.0 年；IS/OOS 对等权领先 +0.184 → +0.010。论文 arXiv 2606.10805，OOS 全部或大部分早于发表，属回顾性检验。
   - 回看 45 日时 IS 只有 0.745：对窗口敏感。

# 590_deeparies_adaptive_rebalancing_interval

- 状态：PENDING（作者自审）。选样：strategies/ 中前几轮未逐个深审或复现的 110 个（排除 69 个 INVALID 和 18 个已审），按文件头全样本超额 Sharpe 排序，本轮第 5 名。
- 结论：**FAIL**。建议：**作废**。
- 一句话：基准选错：用 SPY（波动 17.9%）比一个年化波动 7.5% 的多资产组合；对同池等权 +0.09，OOS −0.20，对 SPY 的 OOS −0.37。

## 声明数字（文件头 Key numbers）

| 项目 | 值 |
|---|---|
| 样本 | 2009-01-02 至 2025-12-31（17.0 年），IS/OOS 分界见下 |
| 全样本 Sharpe（原始 / 超额） | 0.990 / 0.832 |
| 自带基准超额 Sharpe / 领先 | 0.791 / +0.042 |
| IS / OOS 超额 Sharpe | 1.158 / 0.327 |
| 年化波动（策略 / 基准） | 0.075 / 0.179 |
| CAGR / MDD | 0.074 / -0.217 |
| 参数组（文件头 / 日志） | 7 / 7 |
| 论文 | arXiv 2510.14985 |

## 重跑与独立对比（本轮）

- 作者代码重跑（逐字节副本，2026-12-04）：全样本 Sharpe 与文件头差 4.4e-15。
- 独立对比（`repro/uniform30.json`，Ken French RF；同池月度等权按作者默认单边摩擦计费）：

| 口径 | 策略 | 同池等权 | 差 | SPY |
|---|---|---|---|---|
| 全样本超额 Sharpe | 0.818 | 0.728 | +0.090 | 0.785 |
| IS | 1.150 | 0.817 | +0.333 | — |
| OOS | 0.305 | 0.500 | -0.195 | 0.680 |

- 对同池等权：差 +0.090，95% CI [-0.146, 0.321]，单边 p=0.2185；对 SPY：差 +0.033，CI [-0.314, 0.364]。DSR(N=3140)=0.4221。

## 审阅（8 项）

1. **前视**：信号截至 t 收盘，下一交易日开盘成交。代码中负向 shift / bfill / center 窗口 / iloc[t+1] 命中 0 处。未发现前视。
2. **选池**：The asset universe is a fixed list of ETFs selected with knowledge of which funds survived, as disclosed in the README. This introduces asset-selection and survivorship bias. Historical fund returns reflect constituents 
3. **基准**：自带基准 SPY 买入持有；应比同池等权或同波动股债组合。
4. **无风险利率**：超额 Sharpe 用 BIL 日收益（作者）；本轮用 Ken French 日度 RF 复算，差异 ≤0.03。文件头/README 首页表仍以原始 Sharpe 为主（原始−超额 0.16）。
5. **成本**：2 bps transaction cost plus 3 bps modeled slippage, for 5 bps per side on each dollar of gross buy and sell notional. The open rebalance deducts both as a propo… 年化换手约 0.12（全期 2.01 ÷ 年数）。
6. **参数调优**：参数组 7（日志 7）。IS 变体最高为 shock_vol_ratio=1.35=1.164，默认 1.158；默认不是最高，未见按 IS 结果挑默认值。
7. **声明与代码一致性**：重跑数字与文件头一致（Sharpe 差 4.4e-15）。
8. **其他**：样本 17.0 年；IS/OOS 对等权领先 +0.333 → -0.195（方向翻转）。论文 arXiv 2510.14985，OOS 全部或大部分早于发表，属回顾性检验。
   - 论文核心“自适应再平衡间隔”：固定 5 日间隔 IS 1.152 对默认 1.158，几乎无贡献。
   - IS 1.16 → OOS 0.33，衰减严重。

# 事前登记 / Pre-registration — `<H-YYYY-NNN>`

> 规则：先写后跑，写完不改。文件的 sha256 由 `python -m qredo register` 记入 `trials.csv`；之后任何修改都会让评估结果变成 `VOID`。
> 需要改动时：**新建**一个 id（例如 `H-2027-001b`），在下方“偏离说明”里写清改了什么、为什么、在看过哪些数据之后改的，再重新登记；旧 id 的试验仍计入 N。

## 1. 假设（一页以内）
- **经济机制**：为什么这个信号应该有效？谁在亏钱给你？（不能只写“论文说有效”。）
- **预期方向**：例如“过去 12 个月收益高的资产，下个月超额收益更高”。
- **信号公式**：精确到可以直接写代码，含所有窗口、滞后、标准化。
- **参数（固定值，不是区间）**：见下面 JSON 的 `hypothesis.params`。网格搜索只能在设计段做，并且每个网格点都要记入试验账本。
- **会证伪它的结果**：事先写下“出现什么结果我就承认它无效”。

## 2. 宇宙（必须按时点）
- 规则（登记时就能机械执行，例如“登记日已上市满 5 年、过去一年日均成交额前 N 的美国 ETF”）。
- 个股策略：必须有按时点的成分股（含退市股）。拿不到就停在这里，结论写“不可评估”。

## 3. 基准（四层，全部写死）
1. 现金：Ken French 日度 RF（之后用 BIL 衔接）。所有 Sharpe 都是扣 RF 的超额 Sharpe。
2. 同池等权：同一资产池、同一调仓频率、同一成本。
3. 被动可投资替代：`SPY`、`SPY60_IEF40`（月度再平衡）、`SPY_VOLMATCH`（与策略同波动的 SPY+现金）。
   另可登记“朴素替代”（例如 60 日逆波动率），用来检验“论文核心组件有没有贡献”。
4. 随机安慰剂：≥200 个同池、同频、换手匹配的随机组合（有目标权重时用“打乱调仓日期”的权重）。
`gating` 列出必须显著跑赢的基准（至少 EW + 一个被动替代）。

## 4. 样本切分（三段，最后一段只开一次）
- 设计段：只用来定参数，可以反复试，每次都记账。
- 验证段：设计段选出的少数候选各验证一次。
- 锁箱：最后一段（≥5 年，或登记日之后的真正前向数据）。整个假设族只开一次，用 `python -m qredo open-lockbox` 记账；无论结果好坏都发布。
- 参数取自论文的：锁箱只能是论文发表**之后**的数据（`post_publication_start`）。
- 功效：锁箱年数 ≥ (z/目标Sharpe)²；不够就写“不可评估”，不要硬下结论。

## 5. 成本
- 单边 bp（大盘 ETF 3–5，行业/商品 ETF 5–10，大盘个股 5–10，小盘 15–30；空头借券年化 100–300）。
- 同时报 0、1×、2×、4× 成本，盈亏平衡成本；2× 下所有闸门仍须通过。

## 6. 停止规则
- 试验预算（`trial_budget`）：本族最多跑多少次回测；超出则本族全部降为“探索”。
- 锁箱打开即停止本族参数修改；失败就结束，不允许“修一下再开”。
- 达到预算或时间上限仍无候选通过验证段 → 结束本族，结论“无证据”。

## 7. 偏离说明（只能追加）
- （空）

## 机器可读部分（评估器只读这一段）

```json
{
  "id": "H-2027-001",
  "family": "multiasset-trend",
  "registered_at": "2027-01-04T10:00:00+01:00",
  "author": "<name>",
  "retro": false,
  "hypothesis": {
    "mechanism": "<经济机制>",
    "direction": "<预期方向>",
    "signal": "<精确公式>",
    "params": {"lookback_days": 252, "skip_days": 21, "top_k": 2},
    "falsified_if": "<事先写下的证伪条件>"
  },
  "universe": {
    "tickers": ["SPY", "TLT", "GLD", "DBC", "EFA"],
    "rule": "<机械规则，例如登记日上市满5年且ADV前N>",
    "point_in_time": true
  },
  "rebalance": "M",
  "costs": {"bps_per_side": 5, "series_cost_bps": 5, "stress_multipliers": [2, 4], "borrow_bps_ann": 0},
  "benchmarks": {
    "pool_ew": true,
    "passive": ["SPY", "SPY60_IEF40", "SPY_VOLMATCH"],
    "simple_alternatives": [{"name": "InvVol60", "type": "invvol", "lookback": 60}],
    "gating": ["EW", "SPY", "SPY60_IEF40"]
  },
  "sample": {
    "start": "2007-01-03",
    "design_end": "2015-12-31",
    "validation_end": "2019-12-31",
    "end": "2026-11-30",
    "lockbox_min_years": 5,
    "post_publication_start": null
  },
  "target_sharpe_ann": 0.5,
  "gates": {"alpha": 0.05, "dsr_min": 0.95, "placebo_pct_min": 0.95, "pbo_max": 0.2, "lockbox_ratio_min": 0.5,
            "block_len": 21, "n_boot": 4000, "n_placebo": 1000, "bh_q": 0.05, "power": 0.5},
  "stopping_rule": "<见第 6 节>",
  "trial_budget": 20
}
```

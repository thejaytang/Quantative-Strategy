# REVIEW（Codex 自审）— 966_robust_portfolio_selection_under_recover

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。审查在单独的会话中进行，本会话未编写策略。
- 审查时间：2026-11-28 16:14:00 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器在审查副本执行 `cd /workspace/codex_runs/quant_burn/review_runs/966_robust_portfolio_selection_under_recover_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-28 15:17:02 CET（Europe/Oslo），耗时 17 秒，退出码 0，状态为已回测。
- 日志：`/workspace/codex_runs/quant_burn/review_runs/966_robust_portfolio_selection_under_recover_self/codex_rerun_logs/rerun_20261128_151744.log`，实算 SHA-256 为 `594dca422f4a4ea95f520a41a82bc2fc4559984a4c0f90ab50ad4230917058fd`。与 `backtest_results.md:6–10` 的运行时间、退出码、摘要成交数及哈希一致，报告内嵌日志逐字一致。报告第 5、7 行记载原目录的命令与日志路径，审查副本中的 `logs/run_20261128_151702.log` 与上述日志逐字节相同。本会话复用编排器的官方日志，未另行运行回测。

## 数字核对

`backtest_results.md:15–32` 的全部日志行均匹配，包括样本内变体以及策略与基准各期的统计。`RESULTS_JSON` 与对应单行统计一致。样本内 353 笔与样本外 276 笔合计 629 笔。每笔计数来自超过数值阈值的单只 ETF 模拟调整，并伴随持仓、现金和费用更新（`strategy.py:284–309, 328–329, 398–399`）。

```text
IS strategy: {"cagr": 0.0510214357815304, "ann_vol": 0.03522290746010005, "sharpe": 1.4305381576450598, "sharpe_excess": 1.2803027281795791, "max_drawdown": -0.05993583762349319, "total_return": 0.4878171080337925, "turnover": 1.081956657309501, "n_trades": 353}
IS benchmark: {"cagr": 0.09904638859002812, "ann_vol": 0.07428856200367234, "sharpe": 1.3086959542550138, "sharpe_excess": 1.2365759162589036, "max_drawdown": -0.1121802816211821, "total_return": 1.1255784591170093, "turnover": 0.28919699649894703, "n_trades": 192}
OOS strategy: {"cagr": 0.011845696727166066, "ann_vol": 0.08220099006308465, "sharpe": 0.18444931567024286, "sharpe_excess": -0.1336379416608531, "max_drawdown": -0.22048377588329982, "total_return": 0.07301194068771899, "turnover": 1.1742751870167802, "n_trades": 276}
OOS benchmark: {"cagr": 0.09492964689276917, "ann_vol": 0.13108051466410808, "sharpe": 0.7576594772743007, "sharpe_excess": 0.5580294112390783, "max_drawdown": -0.2163894181474454, "total_return": 0.7206483116148679, "turnover": 0.20575759122089943, "n_trades": 144}
FULL strategy: {"cagr": 0.034055828626896156, "ann_vol": 0.06003220006503171, "sharpe": 0.5879621525020211, "sharpe_excess": 0.35115875263832647, "max_drawdown": -0.22048377588329837, "total_return": 0.5964455224797378, "turnover": 1.1215067546954602, "n_trades": 629}
FULL benchmark: {"cagr": 0.0972808472942932, "ann_vol": 0.10252804670067885, "sharpe": 0.95698604045394, "sharpe_excess": 0.8179468628197424, "max_drawdown": -0.21638941814744528, "total_return": 2.6573729868846305, "turnover": 0.2534507967377834, "n_trades": 336}
BENCHMARK_WEIGHTS: {"SPY": 0.6, "BND": 0.4}
PARAM_COMBOS_TRIED: 7
```

## 主要问题

1. **中｜固定资产池存在幸存者偏差。** 回看时选定七只持续存续的 ETF，没有可按历史时点重建的入池规则或对退市、清盘与合并的处理，样本外分界也为事后设定。结论限于这组基金和这段历史，偏差幅度未测量。见 `config.yaml:2–12`、`strategy.py:76, 96–100, 131–135, 355–372`、`README.md:46`。
2. **中｜DTB3 的观察日缓冲无法还原历史版本。** 程序只从 FRED 读取获取时的历史序列，没有首次发布时刻或修订记录。七个自然日无法覆盖所有可能的延迟或后续修订。现有材料不足以判定某个观测值是否提前进入了信号。见 `strategy.py:104–116, 141–144, 344–353`、`README.md:38, 47`。[FRED 历史版本说明](https://fred.stlouisfed.org/docs/api/fred/realtime_period.html)
3. **中｜开盘撮合与分配现金流采用理想化假设。** 每笔买卖名义金额均扣单边手续费 2 bps 和滑点 3 bps，策略和基准采用同一费率。撮合允许碎股，以观测开盘价同时估算并执行全篮子调整。分红和资本利得分配在除息日开盘即再投资。README 已披露滑点、流动性、实际支付日和其他成本限制。见 `config.yaml:23–26`、`strategy.py:125–138, 270–306, 377–382`、`README.md:29–31, 48`。
4. **低｜月份切换依赖供应商行情行。** 若供应商漏掉所有标的在同一交易日的整行，逐格非空和期末检查仍可能通过，月末识别与成交滞后可能偏离交易所日历。缓存所含日期的报价齐全，本次未与交易所日历逐日核对。见 `strategy.py:122–135, 241–251, 350–353`。
5. **低｜README 所述时序用例缺少随附证据。** `README.md:41` 声称对截断样本、成交日收盘扰动、拆股单位和利率发布日期运行过用例。审查副本及官方日志没有附上这些用例或输出。本次依据代码追踪时序。

## 数据与滞后

- 执行路径只读取免费公开的 Yahoo Finance ETF 日线及公司行动（经 yfinance）与 FRED `DTB3`，并优先读取本地缓存。未发现 CRSP、WRDS、PERMNO、加密资产数据、付费接口、经纪商接口或外部委托代码。BIL 仅用于计算超额 Sharpe。见 `config.yaml:2–7`、`strategy.py:47–65, 68–116, 312–325, 350–354`。[Yahoo 历史数据说明](https://help.yahoo.com/kb/SLN2311.html) · [FRED DTB3](https://fred.stlouisfed.org/series/DTB3)
- 样本内为 2012-01-03 至 2019-12-31，样本外从 2020 年首个交易日开始，至 2025-12-31。变体截断到样本内。主规格由固定配置启动，跨分界延续持仓，之后仍按当时可用的滚动窗口求权重。当前代码没有依据样本外成绩挑选参数的路径，材料不足以追溯配置在本次历史研究之前的选择过程。见 `config.yaml:8–11, 14–42`、`strategy.py:254–266, 359–373, 390–397`。
- 对照论文第 4.2 和 5.2 节，代码保留盒状概率扰动、最坏期望收益约束和分档回收尾部损失。ETF 滚动历史情景、负债代理和滚动收益下限是 README 披露的改编。原论文第 5.2 节用参数化模拟情景构造有效前沿。见 `strategy.py:147–238`、`README.md:9–13, 48–50`。[论文原文](https://arxiv.org/pdf/2303.01167)

## 第二遍：滞后与幸存者偏差

- 从 `main → run_model → monthly_schedule → model_targets → backtest` 逐段重读。信号窗口截至月末 `t` 的收盘，且用的是当日及过去的收盘间收益，无未来收益标签。配置的 1 个交易日滞后令成交发生在 `t+1` 开盘，未发现同收盘信号同收盘成交。见 `config.yaml:24`、`strategy.py:241–267, 302–307, 333–336, 372`。
- 开盘和收盘缺值报错，收益计算也未填补报价。分配因子自过去累乘，成交日只计到当日的分配及开盘。未来分配不改变过去的因子。Yahoo 拆股后的共同单位缩放在同一资产的收益比值与美元头寸中抵消。DTB3 先移动可用日期，再向前延续最近已过缓冲期的观测，没有向过去回填。见 `strategy.py:91–94, 125–144, 254–266, 270–290`。
- 七只策略 ETF 及 BIL 均于预热前成立，行情缓存从首条交易日起就有这些基金的开收盘价，未发现用发行前价格成交。基金名单事后固定，代码要求整段行情齐全，无法按当时信息重建全历史候选池，也没有退市或合并的退出处理。指数敞口来自 ETF 的历史走势，回测没有用今天的指数成份名单重构历史收益。见 `config.yaml:2–11`、`strategy.py:76, 91–100, 125–138, 350–356`、`README.md:46`。[iShares 基金名录](https://www.ishares.com/us/literature/brochure/ishares-product-list-en-us.pdf) · [Vanguard ETF 名录](https://investor.vanguard.com/investment-products/list/etfs?filters=open&managementstyle=index&strategy=total_market_etfs) · [State Street SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [State Street BIL](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**通过。** `backtest` 将原持仓、现金、成交日开盘价、已定目标权重和摩擦率传给 `resize_at_open`（`strategy.py:302–305`）。函数按开盘价标记原持仓，通过二分求出扣除买卖费用后可负担的目标名义金额，再除以同一开盘价得到新持仓数量，实际调整量为新旧持仓之差（`strategy.py:270–290`）。收盘价在数量和现金更新后仅进入当日净值，`previous_value` 只用于收益计算（`strategy.py:306–308`）。基准走同一撮合路径（`strategy.py:377–382`）。数量、名义金额及剩余现金均未使用成交日收盘或更晚的价格。

## 参数敏感性

- 主参数为月度调仓、开盘滞后 1 个交易日、252 日窗口、概率盒宽度 0.30、单项权重上限 50%、2% 的基础负债加 DTB3 日代理、90% 与 100% 的回收档位及其 2.5% 与 5% 尾部质量。收益下限取滞后融资率均值和等权组合最坏期望的较低值。手续费与滑点分别为 2 和 3 bps。见 `config.yaml:12–26`、`strategy.py:153–175, 190–217, 241–250`。
- 官方样本内对照显示，窗口改为 210 或 294 日时，CAGR 约为 5.29% 和 5.16%，年化双边换手分别约为 1.128 和 0.868。盒宽改为 0.20 或 0.40 时，CAGR 约为 5.07% 和 5.19%。手续费与滑点各增至 10 bps 后，CAGR 从 5.10% 降至 4.93%，超额 Sharpe 从 1.280 降至 1.233。仅保留 100% 回收档位时，CAGR 为 5.12%，与主规格接近。见 `codex_rerun_logs/rerun_20261128_151744.log:3–10`、`strategy.py:359–373`。
- 已测的单项改动在样本内总体影响有限。更窄的有效尾部依赖少量极端情景，权重上限、负债规模、调仓频率与执行滞后没有相应对照，无法从这些数字推断它们的影响。主规格样本外 CAGR 约为 1.18%，超额 Sharpe 为 −0.134，最大回撤约为 −22.05%。同段 60/40 基准分别约为 9.49%、0.558 和 −21.64%。这表明样本内表现对历史区间依赖明显，且现有对照不足以将落差归因到某个参数。见 `codex_rerun_logs/rerun_20261128_151744.log:10–13`、`strategy.py:190–204`、`README.md:49`。本次未追加试验或调参。

## 建议

1. 保留主规格及官方日志，以固定 ETF 池、事后分界和样本外弱表现为前提解读结果。
2. 后续若要检验跨时期的稳健性，应预先固定按历史时点可复现的基金入池及退市规则，使用交易所日历，并以可用的历史版本和发布日期核对 DTB3 与基金分配。
3. 随研究记录保存成交日收盘扰动、样本截断和缺整日行情的用例及输出，便于复核数量与时序假设。

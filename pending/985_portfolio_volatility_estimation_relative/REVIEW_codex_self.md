# REVIEW（Codex 自审）— 985_portfolio_volatility_estimation_relative

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写这份策略副本。
- 审查时间：2026-11-28 19:11:16 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器命令为 `cd /workspace/codex_runs/quant_burn/review_runs/985_portfolio_volatility_estimation_relative_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-28 17:12:07 CET（Europe/Oslo），运行 2 秒，退出码 0。日志为 `/workspace/codex_runs/quant_burn/review_runs/985_portfolio_volatility_estimation_relative_self/codex_rerun_logs/rerun_20261128_171233.log`，实算 SHA-256 为 `63af61e111b1f61c5fcad03fcd46ef2cc64c6c67dc12621b6ca8e21716699da7`，与 `backtest_results.md:8` 一致。本会话复用该官方日志，未再次运行策略。

## 数字核对

`backtest_results.md:15` 起的完整日志正文与提供的复跑日志逐字节一致。结果文档列的是原运行路径和日志名，审查副本中的 `logs/run_20261128_171207.log` 也与提供的日志逐字节一致。分段汇总与 `RESULTS_JSON` 一致，样本内 656 笔与样本外 216 笔相加等于全样本 872 笔（`backtest_results.md:9`）。成交笔数按发生非零模拟成交的标的和日期累计（`strategy.py:228`、`strategy.py:298`）。三个区间的策略年化波动、CAGR 和 Sharpe 均低于 SPY。

```text
STRATEGY IS {"cagr": 0.056044846907774115, "ann_vol": 0.10935484248019868, "sharpe": 0.5533879603727877, "sharpe_excess": 0.5070586119611128, "max_drawdown": -0.16421864196112712, "total_return": 1.052521195899213, "turnover": 8.351195757213032, "n_trades": 656}
BENCHMARK SPY IS {"cagr": 0.12119167753037452, "ann_vol": 0.17597643396131865, "sharpe": 0.7385098360070672, "sharpe_excess": 0.7092452750762417, "max_drawdown": -0.3369981365621446, "total_return": 3.519640994650911, "turnover": 0.07583508877520313, "n_trades": 1}
STRATEGY OOS {"cagr": 0.10280638315177182, "ann_vol": 0.14541622779189037, "sharpe": 0.7459476790586651, "sharpe_excess": 0.42312682846840943, "max_drawdown": -0.17759278863862515, "total_return": 0.31287137380238295, "turnover": 11.916893303616625, "n_trades": 216}
BENCHMARK SPY OOS {"cagr": 0.23306740623479438, "ann_vol": 0.15227251194187297, "sharpe": 1.4519917986848496, "sharpe_excess": 1.1429257140456093, "max_drawdown": -0.18755317719784892, "total_return": 0.7910273605223388, "turnover": 0.0, "n_trades": 0}
STRATEGY FULL {"cagr": 0.06404588651683985, "ann_vol": 0.11642776703128073, "sharpe": 0.5915258514891611, "sharpe_excess": 0.4853492295348162, "max_drawdown": -0.19679444173540106, "total_return": 1.6946963222187148, "turnover": 8.972357283065149, "n_trades": 872}
BENCHMARK SPY FULL {"cagr": 0.1399235701788728, "ann_vol": 0.17207817222932306, "sharpe": 0.847504476060132, "sharpe_excess": 0.7752109884594226, "max_drawdown": -0.3369981365621446, "total_return": 7.094800681158189, "turnover": 0.06262425447316103, "n_trades": 1}
```

## 主要问题

1. **高｜事后股票池影响收益和因子本身。** 50 只大盘股在全期固定，且由事后挑选。没有当时有效的成分名单、退市股及退市收益。即使单只股票的成交时间正确，事后名单也同时改变每日市场 CSIE 和个股候选范围，样本外结果仍受此偏差影响。README 已披露。`config.yaml:8`、`strategy.py:145`、`strategy.py:262`、`README.md:41`。
2. **中｜交易日历隐含使用成交日的收盘可用性。** `align_bars` 仅保留 SPY 当日收盘价为正的日期。若某日有开盘但收盘记录缺失，代码可能改变月初调仓日及滞后所用的信号日期。只读检查官方缓存，每行 SPY 均有有效开盘和收盘，该筛选在本次数据中未删除任何行。`strategy.py:120`、`strategy.py:124`、`strategy.py:202`。
3. **中｜样本外为回顾性切分。** 2009 年预热，2010-01-04 起计绩效，样本内截至 2023-03-16，样本外自 2023-03-17 起并承接此前持仓。变体只接触截断后的样本内数据，完整默认运行还核对样本内目标和逐日结果相等。该断言能查跨分割日的数据依赖，两个区间仍共用同一份事后快照，分割日按预印本日期追溯设定。`config.yaml:2`、`strategy.py:302`、`strategy.py:325`、`strategy.py:339`、`README.md:26`、`README.md:43`。[arXiv 版本记录](https://arxiv.org/abs/2303.09330)
4. **中｜撮合与现金可用时间有简化。** 每笔按开盘名义金额扣手续费 5 bp 与滑点 5 bp，合计每边 10 bp。换手按买卖名义金额之和除以成交前净值后年化。基准零交易成本，策略闲置现金不计息。用开盘价同时定量和撮合、碎股、即日卖出款可用及除息日收盘入账均已披露。真实付款日若更晚，这个现金模型可能提前提供再投资资金。`config.yaml:65`、`strategy.py:103`、`strategy.py:208`、`strategy.py:253`、`strategy.py:270`、`strategy.py:297`、`README.md:27`、`README.md:45`。
5. **中｜缺数据时可能产生清仓指令并留下无法退出的持仓。** 截面或滚动历史不足会产生缺失 beta，缺失排名经比较成为零权重。全行缺失因而可被当成现金目标，开盘无价的持仓则无法卖出并可长时间沿用旧估值。官方缓存里的股票和两只 ETF 的 OHLCV 均为有效正值，本次未触发缺价分支。`strategy.py:154`、`strategy.py:187`、`strategy.py:197`、`strategy.py:210`、`strategy.py:254`。
6. **低｜论文口径经改编。** 横截面熵权、OHLC 组合和相对 beta 筛选与所引公式相符。主论文同区间筛选、使用 EODData 全市场和指数，并另算筛中组合的 CSIE beta。此处用固定池和 SPY，将论文图示的 15 只用于实际持仓上限，做月度滞后等权。配套论文隔夜项是开盘相对前收盘，实现加回当日分派并用对应前一日成交量窗口归一化。README 已说明这些口径。`strategy.py:145`、`strategy.py:170`、`strategy.py:197`、`README.md:12`、`README.md:27`、`README.md:42`。[主论文 `2–4](https://www.mdpi.com/1911-8074/16/2/114) · [IE 配套论文式 (23)–(27)](https://www.mdpi.com/1099-4300/23/4/484)

## 数据与滞后

- 输入仅为 Yahoo Finance 公开可浏览的美股和 ETF 日线及公司行动，由 yfinance 获取并缓存。执行路径没有付费 API、CRSP、WRDS、PERMNO、加密货币数据请求、券商接口或下单代码。缓存标的和抓取时间与配置及官方日志一致。`strategy.py:38`、`strategy.py:53`、`strategy.py:72`、`strategy.py:318`、`config.yaml:6`。[Yahoo Finance 历史数据说明](https://help.yahoo.com/kb/SLN2311.html)
- 收盘信号只用信号日及更早的 OHLCV 和已生效分派，滞后一交易日才可用于开盘调仓。BIL 只用于事后计算超额 Sharpe。`strategy.py:116`、`strategy.py:170`、`strategy.py:202`、`strategy.py:279`、`strategy.py:349`。
- 缓存仅有整批抓取时间，代码假设前一交易日的日线和已生效分派在下一次开盘前已齐备，缺少逐条公告、首次可见及修订时间。股息和资本利得分派按 Yahoo 生效日期对齐，成交后才计入现金。若拆股调整对价格、数量、成交量和分派使用一致单位，价格比、成交额权重及收益对换算不变。快照无法证明历史时点确有同口径数据。README 提到的拆并股模拟未列入提供的日志，本会话未重做。`strategy.py:53`、`strategy.py:67`、`strategy.py:129`、`strategy.py:145`、`strategy.py:251`、`README.md:35`、`README.md:43`。

## 第二遍：滞后与幸存者偏差

- **执行路径。** 单独沿日历、因子、目标和撮合重读。`rolling` 向后计算，收益门槛使用已发生的窗口收益，无未来持有期标签或全样本拟合。`shift(1)` 后仅在月初开盘撮合，无同日收盘信号同日收盘成交。缺价留空，不回填信号或成交价，旧估值只向后沿用。另确认 SPY 当天收盘是否存在参与交易日过滤，在本次缓存中未改变日历。逐条发布时间和历史修订仍无法从快照核对。`strategy.py:124`、`strategy.py:129`、`strategy.py:187`、`strategy.py:202`、`strategy.py:248`、`strategy.py:254`、`strategy.py:325`。
- **资产集合。** 代码未加载任何指数成分名册，SPY 仅作日历与指数代理，当前指数成员身份未直接输入筛选。固定名单缺少当时可执行的选池规则以及上市、换码、退市和清算处理，因此存在实质幸存者偏差。SPY 和 BIL 均在 2009 年预热前成立，缓存覆盖全期，本次未见成立前报价回填或样本中途 ETF 退市。`config.yaml:2`、`config.yaml:6`、`strategy.py:262`、`README.md:41`。[SPY 发行人资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [BIL 发行人资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**通过。** `fill_at_open` 用当日有效开盘价标记持仓，无开盘价者只用上一个可用估值参与组合净值并停止该标的成交。目标权重乘开盘净值，减现有开盘名义金额，卖出后按含费可用现金等比例缩减买入金额，再用开盘价把净成交名义金额换成股数。`simulate` 先调用这个函数，再用当日收盘价更新估值，分派也在成交之后入账。同日收盘或更晚的价格均未用于计算成交金额、股数或剩余仓位。`strategy.py:208`、`strategy.py:214`、`strategy.py:217`、`strategy.py:227`、`strategy.py:248`、`strategy.py:253`。

## 参数敏感性

默认用 125 日 beta 和相对收益回看、10 日熵窗口、混合系数 `alpha=1.34`、最多 15 只、最小截面 20 只、月初调仓、滞后 1 个交易日、每边手续费和滑点各 5 bp。入选须满足 `0 < beta ≤ SPY beta` 且同期总收益不低于 SPY。月频、两道门槛和固定股票池也会影响持仓。`config.yaml:59`、`strategy.py:187`、`strategy.py:202`。

下表为官方日志六组样本内结果的四舍五入值（`codex_rerun_logs/rerun_20261128_171233.log:4` 起）。变体保持表列改动以外的配置不变。

| 样本内设定 | CAGR | Sharpe | 最大回撤 | 年化双边换手 |
| --- | ---: | ---: | ---: | ---: |
| 默认 | 5.60% | 0.553 | -16.42% | 8.351 倍 |
| beta 与收益窗口 100 日 | 6.81% | 0.635 | -18.44% | 8.251 倍 |
| beta 与收益窗口 150 日 | 7.54% | 0.727 | -15.51% | 7.052 倍 |
| 熵窗口 8 日 | 3.06% | 0.320 | -25.56% | 7.417 倍 |
| 熵窗口 12 日 | 7.04% | 0.718 | -12.93% | 5.927 倍 |
| 手续费和滑点各 10 bp | 4.73% | 0.477 | -16.76% | 8.344 倍 |

熵窗口小幅变动即明显改变收益、回撤和换手。两个替代 beta 窗口在样本内的 CAGR 均高于默认，但 100 日的回撤更深。成本组仍有正 CAGR，Sharpe 下降。日志没有检验混合系数、持仓上限、最小截面、调仓频率、股票池与滞后的变化，也没有检验参数交互。保留默认值，未用样本外结果择参，未加跑探针。`config.yaml:68`、`strategy.py:325`、`strategy.py:339`。

## 建议

- 将结果限于这批固定股票的回顾性模拟。若需评估跨股票池的表现，先建立按日保留历史成分、代码映射、退市和清算的公开股票池，再预先固定规则与评估区间。
- 以事前可用的交易所日历确定月初日期，保留日线和公司行动首次可用时间。区分无合格股票、数据不足和持仓缺价三种情况，按实际到账日处理可用现金。
- 保留当前默认设定作为对照。后续的窗口、股票池及成本压力检查在样本内预先确定，再保留未用于选择的时段观察。

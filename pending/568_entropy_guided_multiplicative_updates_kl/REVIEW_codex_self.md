# REVIEW（Codex 自审）— 568_entropy_guided_multiplicative_updates_kl

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-27 11:20:28 CET (Europe/Oslo)
- 结论：FAIL
- 复跑：复用编排器在审查副本上的运行日志，本会话未重跑。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/568_entropy_guided_multiplicative_updates_kl_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-27 11:17:57 CET（Europe/Oslo），耗时 1 秒，退出码 0。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/568_entropy_guided_multiplicative_updates_kl_self/codex_rerun_logs/rerun_20261127_111803.log`，实算 SHA-256 为 `1adecf829010310967240b51d0ba6b21de87c74d3932a2c71498697aab1810ee`。与 `backtest_results.md` 的结果一致。

## 数字核对

`backtest_results.md:14–36` 的日志代码块内容与复跑日志逐字节相同，副本中的作者日志也逐字节相同。策略与 SPY 的三段指标均与末行 `RESULTS_JSON` 一致，文件头的全样本成交计数也相同。全样本有 120 次计划调仓、1080 笔模拟成交，样本内外各 540 笔。计数来自逐日非零名义成交比例超过阈值的标的数，代码确有换手和扣费（`strategy.py:193–213, 233–234`）。

```text
PARAM_COMBOS_TRIED: 8
OFFICIAL_TARGET_DIAGNOSTICS: {"scheduled_rebalances": 120, "max_abs_size_gap_z": 0.03676098626941127, "max_abs_momentum_gap_z": 0.03589816758109088}
IS: {"cagr": 0.13877038139674353, "ann_vol": 0.19204003066643896, "sharpe": 0.7732249314182631, "sharpe_excess": 0.7219256041110848, "max_drawdown": -0.34360089743610733, "total_return": 0.9140657918989022, "turnover": 1.4988981652261668, "n_trades": 540}
BENCHMARK SPY IS: {"cagr": 0.15416347775071948, "ann_vol": 0.18853807341694453, "sharpe": 0.8555323232933101, "sharpe_excess": 0.8031503646055821, "max_drawdown": -0.3371724071570215, "total_return": 1.04686662400332, "turnover": 0.19999885714938773, "n_trades": 1}
OOS: {"cagr": 0.1277574841841501, "ann_vol": 0.1617293529643823, "sharpe": 0.8244384701537569, "sharpe_excess": 0.634734016650547, "max_drawdown": -0.18464038615736053, "total_return": 0.8198792085990131, "turnover": 1.1104206024438528, "n_trades": 540}
BENCHMARK SPY OOS: {"cagr": 0.1439613981257366, "ann_vol": 0.1711605758809026, "sharpe": 0.8713405149654103, "sharpe_excess": 0.6922144702225244, "max_drawdown": -0.24496393992794385, "total_return": 0.953880027300772, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.1332593162451387, "ann_vol": 0.17752210705806984, "sharpe": 0.7938452182274479, "sharpe_excess": 0.6797705678034459, "max_drawdown": -0.34360089743610733, "total_return": 2.4833685385674196, "turnover": 1.3049684351976052, "n_trades": 1080}
BENCHMARK SPY FULL: {"cagr": 0.1490592315589503, "ann_vol": 0.1800374792982927, "sharpe": 0.8622063339143873, "sharpe_excess": 0.7497105746623796, "max_drawdown": -0.3371724071570215, "total_return": 2.9993318151886528, "turnover": 0.10015853665516274, "n_trades": 1}
```

## 主要问题

1. **高｜成交数量使用成交日收盘信息。** 先按执行日收盘收益更新旧持仓市值，再根据该市值反推扣费后达到目标权重所需的买卖金额，并在同一收盘生效。违反成交前定量要求，判定 FAIL。`strategy.py:189–211, 272–275`，`README.md:22–23`。
2. **中｜固定名单有事后存续选择。** 九只 ETF 在历史起点确实已经存在，但说明明确选择了存续至今的基金。回测要求全期行情有效，遇到退市、清盘或续接时没有当时可执行的处理规则。`config.yaml:3–9`，`strategy.py:49–61, 264–275`，`README.md:18`。
3. **低｜交易日完整性检查有缺口。** 行情校验检查首尾、顺序和逐格价格，未与交易所日历核对。全市场同一天整行缺失时，日期仍可能通过校验，并把月末信号或一日执行滞后移到错误日期。此次缓存逐格检查未见空字段。`strategy.py:49–61, 154–175, 272–275`。

## 数据与滞后

- 唯一外部数据路径为 `yfinance` 下载的免费公开 Yahoo Finance ETF 日行情。已有缓存与日志的获取时间、标的和日期范围吻合。代码未引用 CRSP、WRDS、PERMNO、收费接口或加密货币数据，且无券商接口或下单代码。`strategy.py:16, 64–104, 264–279`，`config.yaml:3–12`。[yfinance 下载文档](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 行情从 2014-01-02 起预热。样本内为 2016-01-04 至 2020-12-31，样本外为 2021-01-04 至 2025-12-31。正式组合先连续模拟再分段计分，边界处沿用持仓。备选参数只消费截至样本内截止日的数据，正式参数直接取配置。代码未按样本外成绩择参，参数在编写配置之前的研究历史无法由这些文件确认。论文发表于样本末年，样本外是回溯的时间切分。`config.yaml:9–21`，`strategy.py:238–244, 252–262, 281–296`，`README.md:17, 29`。[论文版本记录](https://arxiv.org/abs/2510.24607)
- 成本和滑点已经披露并扣除，正式设置分别为单边成交额的 3 和 5 个基点，买卖分别计费，SPY 仅在首个执行日进场时付费。滑点在模型中作为固定比例扣款，费率没有随交易规模或流动性变化。`config.yaml:20–21`，`strategy.py:44–46, 193–211, 291–296`，`README.md:22–23, 29`。
- 论文第 3.3 节的弹性 KL 对偶、等权先验和代码求解方向相符。行业 ETF、风格代理和月频回归是这份回测的实证设定。README 已说明该资产池替换候选建议的标普 500 大市值个股池，也列明省略的求解和约束模块。`strategy.py:107–151, 154–178`，`README.md:5–11, 18`。[论文正文](https://arxiv.org/html/2510.24607v2)

## 第二遍：滞后与幸存者偏差

- 沿价格、信号、调仓路径复查。`pct_change(fill_method=None)` 计算相邻收盘收益，缺失或无效的价格单元格会报错，未见向前或向后填充。回归窗口止于信号日收盘，月末由日期变化识别，权重按 `close + lag` 登记，配置默认滞后一交易日。原仓承担到执行日收盘的收益，新仓承担后续收益。未见用未来收益作标签或把同日收盘信号按当日收盘成交，执行日收盘仍进入成交定量。`strategy.py:49–61, 154–181, 189–211, 255–257, 272–275`，`config.yaml:13`。
- 回归输入为 ETF 日行情，没有另有发布日期的财报、宏观数据或成分公告。BIL 当日收益仅用于事后计算超额夏普。缓存是事后下载的复权快照，未保留各历史日实际发布时刻或修订版本。单纯对既往价格同比例追溯复权会在相邻收益比值中抵消，供应方历史修订及实际可见时间仍无法从缓存确认。`strategy.py:64–104, 159–177, 216–230, 272–276`，`README.md:16, 29`。
- 核对基金成立与成分时点。历史 SEC 文件在预热前已列出同一组九只行业 ETF，SPY、IWM、MTUM、BIL 也均早于预热期成立。实际使用的是基金自身当期行情，未以今天的指数成分回填历史。按起点已上市的原始九只基金固定名单在当时可行，README 所述的“存续至今”筛法在当时无法执行，代码也未建模基金退市后的仓位处理。`config.yaml:3–12`，`strategy.py:49–61, 159–163, 264–275`，`README.md:18`。[历史 SEC 基金文件](https://www.sec.gov/Archives/edgar/data/1064641/000119312513026152/d459553d485bpos.htm)、[SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy)、[IWM](https://www.ishares.com/us/literature/fact-sheet/iwm-ishares-russell-2000-etf-fund-fact-sheet-en-us.pdf)、[MTUM](https://www.ishares.com/us/products/251614/ishares-msci-usa-momentum-factor-etf-mtum)、[BIL](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**FAIL。** `changes` 含执行日收盘价，`gross_growth` 和 `drifted` 分别给出按该收盘估值的组合增长和旧仓权重。`brentq` 以 `drifted` 为输入求扣费后的剩余资金比例 `net_fraction`。逐标的成交金额等于执行前组合市值乘以 `abs(net_fraction * target - drifted)`，成交后直接令 `weights = target`。因此即使目标权重已在前一日确定，持仓调整的名义金额仍会随成交日收盘改变。即使费率为零，`drifted` 仍然使用执行日收盘。代码没有提前按前收盘或执行日开盘固定份额。`strategy.py:189–211, 272–275`，`README.md:22–23`。

## 参数敏感性

- 正式设定为月末调仓信号、滞后 1 个交易日、252 日回归、弹性惩罚 100、规模和动量目标分别为 0.20 和 0.35 个横截面标准差、成本 3 个基点加滑点 5 个基点。日志含正式组及七个样本内变体，覆盖窗口 210/294、惩罚 50/150、两项暴露目标同步下调或上调，以及成本 10 个基点加滑点 15 个基点。`config.yaml:13–31`，复跑日志第 5–15 行。
- 在日志覆盖的变体中，样本内年化复合收益为 13.46% 至 14.24%，超额夏普为 0.6972 至 0.7357。惩罚的局部变化影响较小。两项目标同步放大时，双边年化换手由低目标组的 1.14 升至高目标组的 1.93。总摩擦由 8 升到 25 个基点，正式设定对照下，样本内年化复合收益由 13.88% 降到 13.59%。这些比较均沿用有定量缺陷的执行模型。两项暴露目标的单独影响、调仓频率和执行滞后变化及变体在样本外的稳定性均无对照可判断。仅复用日志与静态代码，未运行探针或择参。复跑日志第 5–15 行，`strategy.py:281–296`。

## 建议

1. 在执行日前收盘或执行日开盘，依据当时的持仓、现金和参考价确定每只基金的有符号成交份额。模拟收盘时按事先确定的份额计算成交和费用，保留剩余现金及成交后权重偏差。修复后用同一正式配置复跑，同时检查单独改变执行日收盘价时，预先确定的份额保持不变。
2. 用预热前公开的基金名单写清选取规则，补充清盘、退市及缺失整行行情的处理，并用交易所日历识别月末和执行日。更新执行说明与结果记录，关联新的复跑日志和实际审查文件名（`backtest_results.md:4` 当前指向 `REVIEW_codex_self.md`）。

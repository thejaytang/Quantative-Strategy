# REVIEW（Codex 自审）— 871_enhancing_portfolio_optimization_with_de

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-28 04:45:48 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器于 2026-11-28 04:40:55 CET（Europe/Oslo）执行 `cd /workspace/codex_runs/quant_burn/review_runs/871_enhancing_portfolio_optimization_with_de_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，退出码 0，耗时 36 秒。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/871_enhancing_portfolio_optimization_with_de_self/codex_rerun_logs/rerun_20261128_044216.log`。本会话复用该官方复跑日志，重新计算 SHA-256 得 `3a41d3090c20b54cff38948d4f7cabe860a496721f5bd36c72e5be0b4e102c72`，与 `backtest_results.md:8` 一致。日志正文与 `backtest_results.md:15–27` 逐字一致。

## 数字核对

```text
DATA_FETCHED_AT: 2026-11-28T03:38:30+00:00
PRICE_ADJUSTMENT: Yahoo split-normalized Open/Close (auto_adjust=False), explicit ex-date distributions
ROBUSTNESS IS lookback_sessions=420: {"cagr": 0.04178854926283404, "ann_vol": 0.07151331488375486, "sharpe": 0.6082990630549363, "sharpe_excess": 0.5424743664929987, "max_drawdown": -0.12048643954661076, "total_return": 0.4445547309298752, "turnover": 12.289630647069098, "n_trades": 9056}
ROBUSTNESS IS lookback_sessions=588: {"cagr": 0.04978114333868122, "ann_vol": 0.05580232705176436, "sharpe": 0.8985858883489941, "sharpe_excess": 0.8137953777796891, "max_drawdown": -0.08374388076682004, "total_return": 0.5472268964850373, "turnover": 10.138668488952876, "n_trades": 9056}
ROBUSTNESS IS slippage_bps=9.0: {"cagr": 0.04302830800022783, "ann_vol": 0.07473746228098145, "sharpe": 0.6011301259341437, "sharpe_excess": 0.5381004879635745, "max_drawdown": -0.1337269553239896, "total_return": 0.4600725786274569, "turnover": 9.754073964814232, "n_trades": 9056}
IS: {"cagr": 0.048125026411351524, "ann_vol": 0.0747429178817243, "sharpe": 0.6663197824850475, "sharpe_excess": 0.6031790919477935, "max_drawdown": -0.13138224255829511, "total_return": 0.5254353301327006, "turnover": 9.758876122234046, "n_trades": 9056}
BENCHMARK equal-weight IS: {"cagr": 0.030082511728899197, "ann_vol": 0.061036297343956054, "sharpe": 0.5161591559363369, "sharpe_excess": 0.4394064314869442, "max_drawdown": -0.17889847758732091, "total_return": 0.3051000555040091, "turnover": 1.0923735716756504, "n_trades": 9056}
OOS: {"cagr": 0.03137463123362094, "ann_vol": 0.09294763939296637, "sharpe": 0.37935182131516043, "sharpe_excess": 0.09798734469608618, "max_drawdown": -0.21298919413548745, "total_return": 0.20305562937166965, "turnover": 25.949545675691223, "n_trades": 6032}
BENCHMARK equal-weight OOS: {"cagr": 0.06879660867238191, "ann_vol": 0.0875426335783095, "sharpe": 0.8039927466362943, "sharpe_excess": 0.5047944553414244, "max_drawdown": -0.16938843455878738, "total_return": 0.4890584682143604, "turnover": 1.278214527321541, "n_trades": 6032}
FULL: {"cagr": 0.041396026776515216, "ann_vol": 0.08249360207624822, "sharpe": 0.5332369620838671, "sharpe_excess": 0.37229789441722355, "max_drawdown": -0.21298919413548723, "total_return": 0.8351835611585896, "turnover": 16.231710079448632, "n_trades": 15088}
BENCHMARK equal-weight FULL: {"cagr": 0.045388785644702834, "ann_vol": 0.0727992620290122, "sharpe": 0.6462686026452963, "sharpe_excess": 0.463872871844166, "max_drawdown": -0.17889847758732091, "total_return": 0.9433702895152649, "turnover": 1.166670539097178, "n_trades": 15088}
PARAM_COMBOS_TRIED: 4
RESULTS_JSON: {"strategy": "871_enhancing_portfolio_optimization_with_de", "data_range": ["2011-01-03", "2025-12-31"], "is": {"cagr": 0.048125026411351524, "ann_vol": 0.0747429178817243, "sharpe": 0.6663197824850475, "sharpe_excess": 0.6031790919477935, "max_drawdown": -0.13138224255829511, "total_return": 0.5254353301327006, "turnover": 9.758876122234046, "n_trades": 9056}, "oos": {"cagr": 0.03137463123362094, "ann_vol": 0.09294763939296637, "sharpe": 0.37935182131516043, "sharpe_excess": 0.09798734469608618, "max_drawdown": -0.21298919413548745, "total_return": 0.20305562937166965, "turnover": 25.949545675691223, "n_trades": 6032}, "full": {"cagr": 0.041396026776515216, "ann_vol": 0.08249360207624822, "sharpe": 0.5332369620838671, "sharpe_excess": 0.37229789441722355, "max_drawdown": -0.21298919413548723, "total_return": 0.8351835611585896, "turnover": 16.231710079448632, "n_trades": 15088}, "benchmark": {"cagr": 0.045388785644702834, "ann_vol": 0.0727992620290122, "sharpe": 0.6462686026452963, "sharpe_excess": 0.463872871844166, "max_drawdown": -0.17889847758732091, "total_return": 0.9433702895152649, "turnover": 1.166670539097178, "n_trades": 15088}}
```

日志中的 IS、OOS、FULL 和全期等权基准逐字段与 `RESULTS_JSON` 一致。实际覆盖 2011-01-03 至 2025-12-31，IS 和 OOS 分别有 9,056 和 6,032 笔模拟成交，合计 15,088 笔，与 `backtest_results.md:9` 一致。代码按单只基金的实际买卖名义额计数，并检查两期笔数均大于零，两期年化换手也均为正。见 `strategy.py:234–249`、`strategy.py:284–285`、`strategy.py:334–340`。

## 主要问题

1. **中｜固定资产池与事后分界限制外推。** 四只基金由研究者事后固定，且样本要求每只基金都有连续可用的开收盘报价。换用其他同类基金、发生停牌或退市时的结果未被覆盖。IS/OOS 分界也是事后设定。README 已披露这些局限。见 `config.yaml:2–6`、`strategy.py:87–102`、`README.md:44–45`。
2. **中｜主动配置在 OOS 落后于同池等权。** 策略的 OOS 年化复合收益为 3.14%，夏普为 0.379，最大回撤为 −21.30%。等权对应为 6.88%、0.804、−16.94%。策略换手明显更高，训练损失只优化扣费前夏普。该对照未归因滑点、配置判断及其相互作用各自的影响。见 `backtest_results.md:22–23`、`strategy.py:138–148`、`strategy.py:252–265`、`strategy.py:342–344`。
3. **低｜全池缺报价的交易日可能被静默跳过。** 日期轴取自任一池内基金有开盘或收盘报价的日期，之后才检查报价完整性。因此，若某个实际交易日全部四只基金缺报或整行丢失，完整性断言不会覆盖该日，信号滞后和隔夜收益可能跨过它。当前缓存中，纳入的日期均有四只基金的有效开收盘报价。见 `strategy.py:91–102`、`strategy.py:194–204`。
4. **低｜收敛状态缺少记录。** 优化允许 `success=False`、`status=1` 且参数有限的结果进入回测。官方日志没有各次拟合的状态，无法从日志判断 100 次迭代上限是否实际影响拟合。见 `config.yaml:21`、`strategy.py:171–178`、`strategy.py:345–355`。
5. **低｜结果文件的路径记录与本次审查交付有出入。** `backtest_results.md:4–7` 记载原策略目录中的运行命令和日志路径，预告的审查文件名也与本次交付的 `REVIEW_OUT.md` 不同。复跑命令和日志取本次编排器提供的路径。复跑日志与审查副本中 `logs/run_20261128_044055.log` 的内容逐字一致。

## 数据与滞后

- 数据来源为 `yfinance` 获取的 Yahoo Finance 免费公开日行情和基金分配记录，可从同一份本地 CSV 快照读取。配置仅含 VTI、AGG、DBC、SHY、BIL、`^VIX` 和 `^TNX`。BIL 只用于报告超额夏普。代码没有接入 CRSP、WRDS、PERMNO、付费接口、加密资产行情或券商下单链路。VTI 基金资料提到所跟踪的 CRSP 指数，策略数据仍是基金自身的公开报价。见 `config.yaml:6–9`、`strategy.py:35–74`、`strategy.py:87–124`、`strategy.py:270–285`。[yfinance 文档](https://ranaroussi.github.io/yfinance/) · [Vanguard VTI 基金资料](https://institutional.vanguard.com/assets/corp/fund_communications/pdf_publish/us-products/fact-sheet/F0970.pdf)
- 开收盘使用拆分归一化的 `Open` 和 `Close`，分配另计。四只基金的收盘收益窗口以信号日结束，`^VIX` 和 `^TNX` 在窗口结束时再滞后一交易日。两者是日度市场状态指标，特征无需对齐月度或季度宏观数据的发布日。现金分配在除息日开盘成交后按旧仓入账。历史报价和分配只保留本次抓取的快照，缺少逐日发布和更正记录。见 `strategy.py:48–51`、`strategy.py:91–124`、`strategy.py:260–266`、`README.md:37–38`、`README.md:47`。[Cboe 十年期国债收益率指数资料](https://www.cboe.com/data/quotes/tnx/dashboard)
- 单边费用 1 基点，基准滑点 4 基点，合计按买卖实际名义金额扣减现金。等权基准按同一开盘仿真扣费。README 已披露开盘报价成交、零碎份额、提前使用卖出所得与除息款，以及缺少市场冲击、容量和税费模拟。见 `config.yaml:12–13`、`strategy.py:234–265`、`strategy.py:342–344`、`README.md:24–25`、`README.md:46`。
- IS 截至 2019-12-31，按两年分组扩展拟合。首个 OOS 开盘成交前按对应信号日与 IS 末日中较早者拟合，后续冻结模型及标准化统计量，仓位连续。官方代码还逐项精确比较仅用 IS 行情运行所得的序列和正式回测的 IS 前缀。见 `config.yaml:2–5`、`strategy.py:164–168`、`strategy.py:197–229`、`strategy.py:319–338`。
- 论文第 3.1 节的 LSTM 实验曾将 VIX 指数序列纳入配置实验。本文代码把 VIX 限于状态特征，并持有 SHY，采用两头注意力池化与等权约束，省略原论文 Transformer 的预训练、微调与扩展宏观面板。README 已说明主要偏离，也区分了原文资产池与本实现。见 `README.md:7–11`、`README.md:48`、`config.yaml:6–9`、`strategy.py:127–148`、`strategy.py:181–230`。[原论文第 3.1、3.2、3.3 节及图 6](https://arxiv.org/pdf/2601.07942v1)

## 第二遍：滞后与幸存者偏差

- **成交时序及补值。** 单独重读从原始报价到信号、成交及估值的执行路径。目标行索引是成交日，实际调用为 `signal = fill - lag`，每个特征窗口最迟结束于信号日。固定滞后一日使 t 日收盘信号在 t+1 日开盘成交。ETF 的开收盘缺价会被拒绝，只有状态指数用过去报价向前延续，最多五个 ETF 交易日，随后再移位。成交日收盘和当日分配都在开盘成交之后处理。见 `config.yaml:10–11`、`strategy.py:94–115`、`strategy.py:120–124`、`strategy.py:181–204`、`strategy.py:225–231`、`strategy.py:257–266`。
- **标签及发布时间。** 对信号索引 `s`，标签的退出开盘和分配位于 `s + lag + 1`。训练信号的最大索引是 `cutoff - lag - 1`，标签至迟于截止日收盘完成，标准化只用同批训练样本。OOS 首次拟合受 IS 截止日限制。指数日收盘额外滞后，未发现执行路径将未来行补进特征或标签泄漏。历史数据修订风险仍在。见 `strategy.py:104–124`、`strategy.py:164–168`、`strategy.py:191–229`。
- **基金上市、退出与成员历史。** 发行方资料显示，四只持仓基金在 2006-03-01 预热起点前均已成立，其中最后上市的 DBC 于 2006-02-03 开始交易。缓存中四只基金自预热起点均有开收盘记录，模拟区间内也未见所选基金退出。策略未回填上市前基金报价，也未用当前指数成分回建历史持仓。可以在初始成交前知道这四只基金的存在，代码和文档却缺少在当时选定这四只基金的记录或筛选规则，也没有退市清算和换入逻辑。因而仍存在事后选池及幸存者偏差，结论只适用于该固定池。见 `config.yaml:2–9`、`strategy.py:87–102`、`strategy.py:197–204`、`README.md:44–45`。[VTI](https://institutional.vanguard.com/assets/corp/fund_communications/pdf_publish/us-products/fact-sheet/F0970.pdf) · [AGG](https://www.ishares.com/us/literature/fact-sheet/agg-ishares-core-u-s-aggregate-bond-etf-fund-fact-sheet-en-us.pdf) · [DBC 上市记录](https://www.invesco.com/us-rest/contentdetail?contentId=43ea9dbafd6b4510VgnVCM100000c2f1bf0aRCRD&dnsName=us) · [SHY](https://www.ishares.com/us/products/239452/ishares-1-3-year-treasury-bond-etf-shy)

## 成交数量检查

**PASS。** `rebalance_at_open` 用成交日开盘价对旧持仓计价，加上期初现金求组合价值，再用滞后目标权重计算买卖名义额。资金不足时按扣费后的可用现金缩减买入，成交后份额也除以同一开盘价。成交日的收盘价及当日分配均未传给数量计算，`previous_value` 只用于计算收益。因此，名义额、份额及缩量后的剩余仓位均无需成交日收盘价或更晚的价格。见 `strategy.py:234–249`、`strategy.py:252–266`。

## 参数敏感性

- 正式规格为 504 交易日回看、21 日窗口、最少 504 个训练样本、每两年扩展拟合、主动权重混合比例 0.75、L2 惩罚 0.02、最多 100 次迭代。信号与状态各滞后一日，基准单边费用和滑点分别为 1 与 4 基点。见 `config.yaml:10–24`。
- 官方日志只对 IS 做了三个替代情景。回看 420、504（正式）、588 日的 IS 夏普约为 0.608、0.666、0.899，年化换手约为 12.29、9.76、10.14 倍。几个回看都高于 IS 等权夏普 0.516，但优势幅度随窗口变化。正式窗口将单边滑点从 4 提高到 9 基点后，IS 夏普从 0.666 降到 0.601，年化复合收益从 4.81% 降到 4.30%。见 `codex_rerun_logs/rerun_20261128_044216.log:3–7`。
- 代码将替代规格截断在 IS，正式 OOS 使用配置中的原值。三个单因素情景只能说明回看与摩擦有影响。窗口长度之外的模型参数、参数交互及 OOS 敏感性缺少证据。结合正式 OOS 的高换手和等权对照，样本外配置收益的稳健性证据不足。本会话只复用官方证据，未加做探针或选择参数。见 `strategy.py:319–338`、`codex_rerun_logs/rerun_20261128_044216.log:8–9`。

## 建议

- 入库时把正式 OOS 与同池等权的对照放在结果摘要，并将官方运行路径和自审文件名同步到索引。
- 后续研究先记录拟合收敛状态，并用交易所日历核对全池缺报。若继续研究配置效果，应预先登记当时可执行的基金纳入、退市处理与成本规则，再用时间顺序明确的新留出区间评估。

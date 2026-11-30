# REVIEW（Codex 自审）— 493_dynamic_inclusion_and_bounded_multi_fact

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写此策略副本。
- 审查时间：2026-11-27 09:00:11 CET（Europe/Oslo）
- 结论：待修
- 复跑：编排器在策略字节副本中执行 `cd /workspace/codex_runs/quant_burn/review_runs/493_dynamic_inclusion_and_bounded_multi_fact_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-27 08:48:48（Europe/Oslo），耗时 2 秒，退出码 0，状态为已回测。日志 `/workspace/codex_runs/quant_burn/review_runs/493_dynamic_inclusion_and_bounded_multi_fact_self/codex_rerun_logs/rerun_20261127_084848.log`，SHA-256 为 `acd18256622d06de3ddcb47608037203d578439431b8667e8932ad62d7ec4447`。结果与 `backtest_results.md` 一致。

## 数字核对

`backtest_results.md:15` 起嵌入的全部 17 行与复跑日志逐字节一致，所含 `RESULTS_JSON`、样本内敏感性结果和摘要均相同。工作副本中保存的原始运行日志 `logs/run_20261127_084240.log` 也逐字节一致。`backtest_results.md:9` 记录的全样本 602 笔等于样本内 323 笔加样本外 279 笔。代码统计每次调仓的非零 ETF 成交差额，副本检查在 32 个交易日观察到非零笔数，确认回测确有模拟买卖。`strategy.py:242`、`strategy.py:245`、`strategy.py:272`。

```
IS: {"cagr": 0.11105759912214586, "ann_vol": 0.15055534657521594, "sharpe": 0.7750634693193862, "sharpe_excess": 0.758730594097137, "max_drawdown": -0.1989142624561, "total_return": 1.5757469216375868, "turnover": 0.24857844368617488, "n_trades": 323}
BENCHMARK IS: {"cagr": 0.11262652038624776, "ann_vol": 0.15118395480395316, "sharpe": 0.7818059818433777, "sharpe_excess": 0.765528953755067, "max_drawdown": -0.19938719795069693, "total_return": 1.6086088457527614, "turnover": 0.20718443562999292, "n_trades": 323}
OOS: {"cagr": 0.14672014566503977, "ann_vol": 0.19309460169339146, "sharpe": 0.8062252678219488, "sharpe_excess": 0.675106969257846, "max_drawdown": -0.35897856105858317, "total_return": 1.6017066506341475, "turnover": 0.11463772210341333, "n_trades": 279}
BENCHMARK OOS: {"cagr": 0.14821187600645347, "ann_vol": 0.19549859096640126, "sharpe": 0.8053665781475849, "sharpe_excess": 0.6758714497843512, "max_drawdown": -0.3639634481952475, "total_return": 1.6254364514029342, "turnover": 0.07026712063326832, "n_trades": 279}
FULL: {"cagr": 0.126516997682117, "ann_vol": 0.17045393802769815, "sharpe": 0.7846240919083144, "sharpe_excess": 0.7116043255848308, "max_drawdown": -0.3589785610585835, "total_return": 5.701337896374921, "turnover": 0.18999602072751176, "n_trades": 602}
BENCHMARK FULL: {"cagr": 0.1280529430432047, "ann_vol": 0.1719584690443361, "sharpe": 0.7871911157962701, "sharpe_excess": 0.7148139146769596, "max_drawdown": -0.3639634481952475, "total_return": 5.848736751091491, "turnover": 0.14730012290776745, "n_trades": 602}
PARAM_COMBOS_TRIED: 7
```

## 主要问题

1. **高｜执行日收盘定量。** 调仓目标由前一交易日数据确定。执行日先用当天最终收盘收益更新旧仓权重，再据此计算含费买卖差额，并在同一收盘时点把仓位精确改到目标。最终收盘价在成交前未知，因此这组精确成交金额无法在收盘前确定。`README.md:19` 写明信号滞后与收益归属，尚未披露收盘后定量并按同一收盘成交的假设。本次判为待修的直接原因是执行定量的时点。`strategy.py:191`、`strategy.py:216`、`strategy.py:233`、`strategy.py:242`、`strategy.py:246`。
2. **高｜固定现存 ETF 名单。** 资产历史长度、流动性和波动率筛选可以逐日按已有行情计算，但只在回顾性所选的 20 只 ETF 中进行。历史上合资格、后来清盘或合并的基金不在名单内，也没有可按历史日期应用的基础资产池生成规则。基准共享该名单，结果只反映这一选池内因子倾斜的差异。`config.yaml:3`、`strategy.py:125`、`strategy.py:187`、`strategy.py:322`、`README.md:26`。
3. **中｜样本外为历史留出。** 代码按 2018-12-31 切分，2019-01-02 起承接上一段持仓及首日的调仓，默认五组参数扰动只用样本内行情，正式策略和等权基准各做一次连续模拟。论文到 2026-01-08 才提交，且当前材料缺少样本外行情启封前锁定资产池和参数的记录。README 对历史留出的表述与实现一致。`config.yaml:29`、`strategy.py:276`、`strategy.py:309`、`strategy.py:313`、`README.md:18`、`README.md:24`。[arXiv 论文提交记录](https://arxiv.org/abs/2601.05428)
4. **中｜日历与中途退市处理。** 日历直接采用 SPY 返回的日期，首尾检查和已有日期的缺价检查无法发现中间整行漏失。遇到这种缺口，收益会跨日合并，调仓日或信号滞后也可能随之偏移。持有资产失去有效报价时回测直接报错，缺少停牌、合并或清盘现金结算路径。复跑完成，未见后者触发。`strategy.py:129`、`strategy.py:142`、`strategy.py:175`、`strategy.py:222`、`strategy.py:227`。
5. **低｜论文改编仍有未列明差异。** README 已披露 ETF 低波动替代价值和质量因子。实现还采用截面排名、最终权重限幅和调仓间权重漂移，论文的因子清理采用缩尾及标准分，第 12 节写的是调仓间保持权重固定。论文第 15.4 节的动量公式在分母同时扣除回看期和跳过期，代码将长端直接置于信号日前 252 个交易日，README 给出的两个端点与代码一致。论文附录另有市值加权对照，本次日志只有同准入等权对照。`README.md:11`、`README.md:13`、`strategy.py:145`、`strategy.py:152`、`strategy.py:186`、`strategy.py:233`、`strategy.py:322`。[论文第 10–15 节及附录 A](https://arxiv.org/html/2601.05428v1)

## 数据与滞后

- 正式路径只读取缓存或经 yfinance 获取 Yahoo Finance 免费公开日线。字段限于 `Close`、`Adj Close` 和 `Volume`。SPY 提供日历，BIL 复权日收益仅用于计算超额夏普，组合现金按零收益计。代码和配置没有 CRSP、WRDS、PERMNO、付费接口、加密数据抓取、券商接口或下单代码。此次敏感性检查使用同一批缓存，禁止行情请求。`strategy.py:20`、`strategy.py:67`、`strategy.py:82`、`strategy.py:129`、`strategy.py:141`、`strategy.py:231`、`strategy.py:268`、`config.yaml:3`、`config.yaml:24`。[yfinance 数据来源文档](https://ranaroussi.github.io/yfinance/index.html)
- 默认信号使用前一交易日收盘和整日成交量。无财报、基本面或宏观字段需要对齐发布日期。缓存只记录抓取时刻，没有历史日线发布时间或当时的数据版本。后续拆股、分配对过去同一标的价格施加的共同缩放会在价格比值中抵消，供应商更正仍可能影响价格、成交额阈值和入选名单。`strategy.py:71`、`strategy.py:98`、`strategy.py:139`、`strategy.py:182`、`strategy.py:186`、`strategy.py:191`、`README.md:19`、`README.md:26`。[Yahoo 复权规则](https://help.yahoo.com/kb/SLN28256.html)
- 买入与卖出各按该侧成交金额扣 5 基点费用加 5 基点滑点。模型联立计算扣费后净值与双边绝对成交额，避免费用从目标仓位之外凭空支付。换手单边化并含买卖不平衡的现金对应项。README 已披露固定滑点和未模拟资金规模或市场冲击。`config.yaml:47`、`strategy.py:44`、`strategy.py:210`、`strategy.py:217`、`strategy.py:244`、`README.md:20`、`README.md:26`。

## 第二遍：滞后与幸存者偏差

- **时点与泄漏。** 从价格装载、筛选、评分到成交重新追读。对齐保留空值，`pct_change(fill_method=None)` 禁止用前值补齐，滚动窗向后看，动量两端均为正向 `shift` 得到的历史值。横截面排名只读滞后行，收益标签和 BIL 均未进入选池或权重计算。执行日收盘到收盘收益先归旧仓，新仓从下一段收益起作用，未发现当天收盘生成因子信号后当天成交。执行差额仍用当天收盘定量。副本将 2010-07-01 的 SPY 执行收盘价单独提高 1%，目标权重逐项相同，SPY 的模拟卖出金额占扣费前净值的比例由 0.423599% 变为 0.481834%。财报和宏观发布滞后不适用，行情版本的限制见上一节。`strategy.py:141`、`strategy.py:182`、`strategy.py:186`、`strategy.py:191`、`strategy.py:222`、`strategy.py:233`、`strategy.py:242`、`strategy.py:246`、`strategy.py:268`。
- **上市、退市与成分。** 逐只行情按 SPY 日期对齐，上市前的空值保留，准入依赖 253 个连续有效收盘，代码未另行核对上市日。缓存中 XLRE、XLC 首条有效报价分别为 2015-10-08 和 2018-06-19，与发行人所列上市日一致，正式参数下首次获得正目标权重分别为 2017-01-03 和 2019-07-01。策略直接使用 ETF 自身历史收益，不加载历史或当前指数成分表，也不回填底层持仓。保留的问题是事后固定 ETF 名单及缺少历史清盘和合并记录，规则无法从当时信息重建该候选名单。`config.yaml:3`、`config.yaml:14`、`config.yaml:20`、`strategy.py:137`、`strategy.py:182`、`strategy.py:187`、`strategy.py:227`。[XLRE 上市信息](https://www.ssga.com/us/en/institutional/etfs/state-street-real-estate-select-sector-spdr-etf-xlre)、[XLC 上市信息](https://www.ssga.com/us/en/institutional/etfs/state-street-communication-services-select-sector-spdr-etf-xlc)

## 参数敏感性

主参数包括 1 月和 7 月的调仓频率及 1 个交易日信号滞后、253 日连续行情、60 日平均美元成交额至少 1,000 万、60 日年化波动率上限 60%、至少 4 只合资格、动量两端距信号日 252 和 21 日、动量与低波动各占 50%、倾斜强度 0.40、权重上下界为等权的 0.75 和 1.25 倍、单边费用和滑点各 5 基点。`config.yaml:33`、`config.yaml:35`、`config.yaml:41`、`config.yaml:47`。

在 `sensitivity/` 下用临时副本和同一行情缓存运行。沿用配置中的五个样本内单参数扰动，另固定将信号滞后从 1 日改为 2 日，调仓日期不变。先用截断到 2018-12-31 的输入运行样本内，五组原有扰动的全套样本内指标与日志完全一致。随后对预定的全部六组做一次全程模拟并切分，逐组与同条件等权比较。各组全程模拟的样本内日收益、换手与笔数均等于截断行情运行结果。未用样本外结果选择参数。`config.yaml:50`、`strategy.py:276`、`strategy.py:313`。

| 单项扰动 | 样本内 CAGR | 样本外 CAGR | 全样本 CAGR |
|---|---:|---:|---:|
| 正式参数 | 11.1058% | 14.6720% | 12.6517% |
| 倾斜 0.30 | 11.1278% | 14.6762% | 12.6660% |
| 倾斜 0.50 | 11.0985% | 14.6952% | 12.6575% |
| 成交额门槛 750 万美元 | 11.0914% | 14.6720% | 12.6435% |
| 成交额门槛 1,250 万美元 | 10.9636% | 14.7980% | 12.6247% |
| 单边滑点 20 基点 | 11.0415% | 14.6326% | 12.5981% |
| 信号滞后 2 日 | 11.1251% | 14.6874% | 12.6694% |

- **样本内。** 所有组的 CAGR、普通夏普和超额夏普均低于各自等权基准，换手高于基准。最大回撤是否改善随倾斜强度变化。
- **样本外。** 各组的 CAGR 均低于各自等权基准，最大回撤较小，换手较高。夏普优势不稳定。正式组相对基准的普通夏普差为 +0.000859，倾斜 0.30 时为 −0.000004。正式组的超额夏普差为 −0.000764，倾斜 0.50 时为 +0.000908。
- **全样本。** 各组的 CAGR、普通夏普和超额夏普均低于各自等权基准，最大回撤较小，换手较高。这些结论限于已跑的扰动。最低入选数与流动性、波动率硬阈值可以触发仓位突变，因子配比、权重边界、调仓频率和其他资产池均未作敏感性检验。延长信号滞后未改变执行日收盘定量模型。`strategy.py:152`、`strategy.py:187`、`strategy.py:194`、`strategy.py:242`。

## 建议

1. 在成交时点前冻结模拟交易数量，按之后的成交价计算费用和实际权重，保留现金余量与权重偏差。可用已知的前收盘价对下一日成交定量，或明确增加一个执行时点。沿用事先锁定的因子参数，同时重跑等权对照并补充执行时序说明。
2. 用当时可查的上市、合并和清盘记录重建逐期 ETF 候选池，补齐终止报价和清算收益，并以独立交易日历检查行情缺行。保留现有结果的历史留出定位，更新 README 中和论文的差异说明。

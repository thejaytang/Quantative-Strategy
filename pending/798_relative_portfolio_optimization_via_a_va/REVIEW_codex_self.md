# REVIEW（Codex 自审）— 798_relative_portfolio_optimization_via_a_va

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写此策略副本。
- 审查时间：2026-11-27 20:04:56 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器的正式复跑，本会话未另跑。命令 `cd /workspace/codex_runs/quant_burn/review_runs/798_relative_portfolio_optimization_via_a_va_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始时间 2026-11-27 20:00:59 CET（Europe/Oslo），退出码 0，耗时 7 秒。日志 `/workspace/codex_runs/quant_burn/review_runs/798_relative_portfolio_optimization_via_a_va_self/codex_rerun_logs/rerun_20261127_200135.log`，实算 SHA-256 为 `b8617c9fa5e49fb6524aa153dc498dfe502404e17ea201a6cc4c4518c555e028`。哈希、起始时间、耗时、退出码和结果与 `backtest_results.md:6–36` 一致。该文件第 5、7 行记录原目录的命令与日志路径，编排器提供的是审查副本的路径。副本中的两份 `logs/` 日志具有相同哈希。状态为已回测。

## 数字核对

`backtest_results.md:15–35` 的 21 行与复用日志逐字节一致，涵盖样本内敏感性、约束诊断、策略及基准指标。日志第 21 行 `RESULTS_JSON` 的策略分期指标、全期基准指标与对应独立行一致。策略样本内 207 笔与样本外 168 笔合计 375 笔，也与 `backtest_results.md:9` 一致。代码按各 ETF 的买卖名义金额计数，剔除浮点量级的小额变动，并要求两期均有模拟成交（`strategy.py:210–233`、`strategy.py:321–325`）。

日志第 15–20 行原文如下。

```text
IS: {"cagr": 0.11164491576618985, "ann_vol": 0.1421065399302003, "sharpe": 0.8161660913017846, "sharpe_excess": 0.7990412171195661, "max_drawdown": -0.1637399831838814, "total_return": 1.5880052551985329, "turnover": 3.442155482171979, "n_trades": 207}
BENCHMARK_IS: {"cagr": 0.08328766362763318, "ann_vol": 0.08605933713188864, "sharpe": 0.9728090846188534, "sharpe_excess": 0.9437933515052555, "max_drawdown": -0.11109735985747349, "total_return": 1.051836203361832, "turnover": 0.28176819468691133, "n_trades": 216}
OOS: {"cagr": 0.1292844170193106, "ann_vol": 0.17102290928949046, "sharpe": 0.7968281502826211, "sharpe_excess": 0.6488650808764967, "max_drawdown": -0.24104053362697742, "total_return": 1.3376807432012363, "turnover": 4.5954246956489095, "n_trades": 168}
BENCHMARK_OOS: {"cagr": 0.11209840009863092, "ann_vol": 0.12355790959788021, "sharpe": 0.9219924600357607, "sharpe_excess": 0.7171908539218067, "max_drawdown": -0.21605940964304382, "total_return": 1.1002455815181262, "turnover": 0.21680673497692537, "n_trades": 168}
FULL: {"cagr": 0.11932584862949125, "ann_vol": 0.15539830385060185, "sharpe": 0.8034730505225837, "sharpe_excess": 0.7234834365601822, "max_drawdown": -0.24104053362697808, "total_return": 5.0499300483811895, "turnover": 3.946567464209603, "n_trades": 375}
BENCHMARK_FULL: {"cagr": 0.0957957876542006, "ann_vol": 0.10412533529198617, "sharpe": 0.9308793145612996, "sharpe_excess": 0.8113233874449558, "max_drawdown": -0.21605940964304393, "total_return": 3.3093599201096, "turnover": 0.25335562781574444, "n_trades": 384}
```

## 主要问题

1. **严重度 中｜基金选择与存续偏差。** 固定名单事后仍有完整行情。材料没有提供历史起点冻结名单的记录，也没有按当时可知信息纳入同类基金及后续退市、清盘基金的规则。结果只能解释为这组基金的历史表现，偏差方向及幅度无法从本次日志确定。（`config.yaml:2–6`、`strategy.py:61–70`、`strategy.py:118–140`、`README.md:22`）
2. **严重度 中｜执行假设偏乐观。** 在除息日开盘即时、无摩擦地再投资分配额，忽略付款日前的资金占用。调仓允许按各资产当日开盘价计算并足额成交零碎份额，以恒定费率近似滑点，未建模开盘深度或成交容量。基准使用同一执行口径。（`strategy.py:206–249`、`strategy.py:289`、`strategy.py:321`、`README.md:21–23`、`README.md:35`）
3. **严重度 中｜缺少相对约束的实际达标统计。** `max_training_failure_rate` 统计滚动历史情景中低于门槛的最大比例，情景未计交易成本，实际模拟按月开盘交易。结果没有报告扣费后样本外持有期的相对门槛未达标率。官方样本外收益年化高于基准，同时波动和回撤幅度更大，BIL 超额夏普更低。（`strategy.py:173–203`、`strategy.py:255–281`、`strategy.py:331–348`、`codex_rerun_logs/rerun_20261127_200135.log:13`、`codex_rerun_logs/rerun_20261127_200135.log:17–18`）
4. **严重度 低｜交易日完整性有检查缺口。** 某一基金缺行会在按日期对齐后产生缺值并报错。若四个序列共同缺失一个中间交易日，现有检查可放过该缺口，月首调仓日和窗口的交易日计数可能偏移。代码没有与独立交易日历核对，本次日志未报告这类缺口。（`strategy.py:100–115`、`strategy.py:131–140`、`strategy.py:168–170`、`strategy.py:185–195`）
5. **严重度 低｜文档与输出细节。** `config.yaml:1` 的策略名在 `798_` 后多了一个空格，原样写入结果 JSON，与目录和报告名称不一致。`README.md:31` 所述收盘扰动、拆股缩放自查未出现在入口或正式日志中，正式入口实际执行样本内逐日相等断言。（`strategy.py:315–320`、`strategy.py:337–348`、`codex_rerun_logs/rerun_20261127_200135.log:12–21`）

## 数据与滞后

- 策略的数据读取限于 Yahoo Finance 经 yfinance 提供的免费公开日线及其本地缓存，列为开盘、收盘、分配和拆股。缓存的标的、字段和下载时间与配置及日志相符。代码无 CRSP、WRDS、PERMNO、加密货币行情、付费接口、券商连接或订单提交路径。BIL 仅作超额夏普的事后参照。（`config.yaml:2–4`、`strategy.py:100–155`、`strategy.py:193`、`strategy.py:255–268`、`strategy.py:315–325`）[yfinance 文档](https://ranaroussi.github.io/yfinance/) · [日线接口](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html)
- 回测每月首个行情交易日开盘成交，信号用前一交易日收盘及此前窗口。佣金 2 bps、滑点 3 bps，按买卖名义金额分别承担单边合计 5 bps，直接从可用现金扣减。策略和 60% SPY／40% AGG 基准采用相同成交及扣费口径。（`config.yaml:3`、`config.yaml:10`、`config.yaml:19–21`、`strategy.py:168–170`、`strategy.py:185–233`、`strategy.py:289`、`strategy.py:321`、`README.md:23`）
- 样本内为 2010-01-04 至 2018-12-31，样本外为 2019-01-02 至 2025-12-31。正式模拟连续持仓，随后按日期切分统计。样本内敏感性使用实际截断的行情，正式路径的样本内逐日结果与截断路径完全相同。入口固定使用配置中的默认参数，代码未按样本外收益选参。样本外逐月用当时可用的历史收益更新情景。现有材料对参数事先确定的依据限于 README 的说明与此入口的行为。（`strategy.py:47–49`、`strategy.py:276–281`、`strategy.py:284–325`、`README.md:22`、`README.md:29–31`、`codex_rerun_logs/rerun_20261127_200135.log:21`）
- 副本的 `strategy.py`、`config.yaml`、`README.md` 及 `backtest_results.md` 与原目录同名文件逐字节一致。代码与 README 对核心模型的描述一致。论文 Remark 2.1 的单投资者问题最大化期末财富期望对数，并对达到基准比例的概率设下限。实现对这一设定做了滚动历史情景及网格化 ETF 配置改编，使用固定 60/40 基准，省略连续市场复制与多人纳什均衡。README 对两个开源参考的描述与其源码、教程相符，运行代码未依赖这两个库。（`README.md:7–17`、`strategy.py:19–32`、`strategy.py:158–203`）[论文全文](https://arxiv.org/pdf/2503.20340) · [期刊版及数据声明](https://doi.org/10.1007/s10203-025-00541-w) · [PyPortfolioOpt 源码](https://raw.githubusercontent.com/PyPortfolio/PyPortfolioOpt/main/pypfopt/efficient_frontier/efficient_cvar.py) · [skfolio 教程](https://skfolio.org/auto_examples/mean_risk/plot_10_tracking_error.html)

## 第二遍：滞后与幸存者偏差

- **成交、行情与情景。** 重新沿行情读取、情景构建到成交复查。按日期对齐后遇缺值报错，未发现前向或后向填充。虽然先构建全期收益数组，每个情景只取 `fill - lag` 及以前已完成的收益，累计连乘也局限在该窗口，未见未来标签进入目标权重。成交日收盘在开盘调仓后才用于估值，前一日收盘信号最早在下一交易日开盘成交。（`strategy.py:51–58`、`strategy.py:100–140`、`strategy.py:185–199`、`strategy.py:236–251`）
- **发布时间。** 无宏观数据或财报输入。分配按除息日计入，数据没有公告时间、支付日及逐日历史数据版本。代码以除息金额开盘已知为假设，静态复查无法确认供应商历史更订及逐条金额的当时可得性。拆股调整若对相关价格与分配一致缩放，不会由价格单位变化本身产生收益信号。局部时间顺序复查未发现同日收盘成交或未来情景泄漏。（`strategy.py:51–58`、`strategy.py:105–112`、`strategy.py:121–126`、`strategy.py:193–199`、`strategy.py:241–249`、`README.md:21`）
- **基金存续。** 发行人资料显示 SPY、QQQ、AGG、BIL 均在预热开始前已成立，未发现成立前回填。计算使用 ETF 自身历史，未载入当前指数成分。这些基金在当时已可纳入候选池，现有材料未给出当时可执行的选择规则。没有退市或清盘处理，能覆盖全期的固定名单仍有基金筛选及存续偏差。（`config.yaml:2–9`、`strategy.py:61–70`、`strategy.py:100–140`、`README.md:22`）[SPY 发行人](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [QQQ 发行人](https://www.invesco.com/us/en/financial-products/etfs/invesco-qqq-trust-series-1.html) · [AGG 发行人资料](https://www.ishares.com/us/literature/fact-sheet/agg-ishares-core-u-s-aggregate-bond-etf-fund-fact-sheet-en-us.pdf) · [BIL 发行人](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**通过。** `simulate` 传入成交日开盘价、按除息分配假设更新的已有份额、现金及滞后目标权重（`strategy.py:236–248`）。`rebalance_at_open` 用开盘价为已有份额估值，以目标名义金额减已有开盘名义金额求买卖额。资金不足时，二分搜索扣费后可承受的目标名义金额，最终以目标金额除以同一开盘价得到新份额。买卖份额是新旧份额之差，名义金额、数量及剩余现金均未使用成交日收盘或更晚价格。当日执行路径在调仓后才读取收盘价并计算当日收益。同一逻辑用于基准。（`strategy.py:206–233`、`strategy.py:249–251`、`strategy.py:321`）

## 参数敏感性

主参数为 252 个交易日回看窗口、21 日重叠情景、95% 置信水平、98% 基准财富比例、1 个百分点权重网格、每月首日开盘调仓、滞后 1 个交易日、60/40 基准及 2 bps 佣金和 3 bps 滑点。（`config.yaml:3–26`、`strategy.py:158–203`）

正式日志第 4–11 行记录六组样本内设定。表中指标取自该日志并四舍五入。未追加试验或改动默认设定。

| 样本内设定 | 年化复合收益 | BIL 超额夏普 | 最大回撤 | 成交笔数 |
| --- | ---: | ---: | ---: | ---: |
| 默认 | 11.164% | 0.799 | -16.374% | 207 |
| 基准财富比例 97.5% | 11.490% | 0.784 | -17.291% | 188 |
| 基准财富比例 98.5% | 10.578% | 0.811 | -15.174% | 247 |
| 置信水平 92.5% | 11.329% | 0.777 | -18.695% | 189 |
| 置信水平 97.5% | 10.622% | 0.810 | -15.603% | 261 |
| 费用及滑点加倍 | 10.973% | 0.787 | -16.458% | 207 |

在已测范围，门槛或置信水平收紧时，年化收益下降、超额夏普升高、成交笔数明显增加。费用与滑点加倍造成的年化收益变化小于已测门槛变化。正式默认设定的 192 次信号中，143 次的无约束最优解未通过约束，滚动训练情景的最大未达标比例为 `0.04741379310344827`。规则对门槛有实质依赖。21 日情景大量重叠，允许的未达标次数取整数，边界附近的情景变化可能使最优权重跳变。日志只覆盖单因素局部扰动，回看长度、情景长度、网格、调仓时点、滞后、基准及基金池的稳健性仍未知。（`strategy.py:173–203`、`strategy.py:292–313`、`codex_rerun_logs/rerun_20261127_200135.log:4–13`）

## 建议

- 保存对照回测起点、当时可得的基金名单与选择依据。若要检验对基金池的依赖，按当时信息构建可选池并记录退市、清盘处理。
- 用同样的月度持有区间报告扣费后的样本外相对门槛未达标率及幅度。若进一步评估执行误差，单独检查付款日到账与观察开盘报价后成交的假设。
- 用交易日历核对共同缺日，并让结果文件的策略标识与运行路径字段分别准确反映配置和实际运行来源。

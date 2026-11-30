# REVIEW（Codex 自审）— 632_non_asymptotic_analysis_of_sgld_with_dis

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-27 18:57:58 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器已回测的官方日志，本审查会话未另行复跑。命令 `cd /workspace/codex_runs/quant_burn/review_runs/632_non_asymptotic_analysis_of_sgld_with_dis_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-27 18:54:34 CET（Europe/Oslo），退出码 0，耗时 21 秒。日志 `/workspace/codex_runs/quant_burn/review_runs/632_non_asymptotic_analysis_of_sgld_with_dis_self/codex_rerun_logs/rerun_20261127_185501.log`。实算 SHA-256 为 `3f1148fb328c16559636b7b67ecda8ca94774cb1f8eb5071430b9673f4080f32`，与 `backtest_results.md:8` 一致。结果文档记录的是原目录命令及日志位置，日志正文与副本所附官方日志逐字节一致。

## 数字核对

```text
DATA_FETCHED_AT: 2026-11-27T17:51:27+00:00
PRICE_ADJUSTMENT: yfinance split-adjusted OHLC (auto_adjust=False), explicit ex-date distributions
ROBUSTNESS (IS only)
Reference half-life 20 2010-01-04..2019-12-31: {"cagr": 0.050843513926711825, "ann_vol": 0.04968345774098554, "sharpe": 1.0231223551586002, "sharpe_excess": 0.9394925697663861, "max_drawdown": -0.08643571399873118, "total_return": 0.6407356184385418, "turnover": 2.186463253000642, "n_trades": 1200}; daily ES=0.007162
Half-life 16 2010-01-04..2019-12-31: {"cagr": 0.0505452525836767, "ann_vol": 0.049770753553269154, "sharpe": 1.015710427942351, "sharpe_excess": 0.9322088387125561, "max_drawdown": -0.0879689412779755, "total_return": 0.6360920273400257, "turnover": 2.4885862731665362, "n_trades": 1200}; daily ES=0.007175
Half-life 24 2010-01-04..2019-12-31: {"cagr": 0.05105721668227359, "ann_vol": 0.0496444863261755, "sharpe": 1.0279833881684308, "sharpe_excess": 0.9443042726574004, "max_drawdown": -0.08534407512475117, "total_return": 0.6440700172806237, "turnover": 1.9653262862839498, "n_trades": 1200}; daily ES=0.007158
Unfiltered empirical losses 2010-01-04..2019-12-31: {"cagr": 0.048667769330660526, "ann_vol": 0.04958016647889706, "sharpe": 0.9833419994122816, "sharpe_excess": 0.899503588825821, "max_drawdown": -0.09542998863221297, "total_return": 0.6071322504716103, "turnover": 1.0049202207296328, "n_trades": 1200}; daily ES=0.007330
Friction x2 2010-01-04..2019-12-31: {"cagr": 0.049695298115865816, "ann_vol": 0.04969488839145806, "sharpe": 1.0008948293324933, "sharpe_excess": 0.917313722398169, "max_drawdown": -0.08734663402383691, "total_return": 0.6229239953284282, "turnover": 2.1862572051782077, "n_trades": 1200}; daily ES=0.007169
PARAM_COMBOS_TRIED: 5
EXECUTION: 1-session signal lag, first fill 2010-01-04 open, 2 bps cost plus 3 bps slippage per side
IS 2010-01-04..2019-12-31: {"cagr": 0.050843513926711825, "ann_vol": 0.04968345774098554, "sharpe": 1.0231223551586002, "sharpe_excess": 0.9394925697663861, "max_drawdown": -0.08643571399873118, "total_return": 0.6407356184385418, "turnover": 2.186463253000642, "n_trades": 1200}; daily ES=0.007162
OOS 2020-01-02..2025-12-31: {"cagr": 0.01218487123174583, "ann_vol": 0.07303197934030717, "sharpe": 0.20236266045707904, "sharpe_excess": -0.1556692521997857, "max_drawdown": -0.17524382807595063, "total_return": 0.07516609625382342, "turnover": 2.8963657199946207, "n_trades": 720}; daily ES=0.011085
FULL 2010-01-04..2025-12-31: {"cagr": 0.03618610914486209, "ann_vol": 0.05951758537596413, "sharpe": 0.6270621385912145, "sharpe_excess": 0.4188778116767271, "max_drawdown": -0.1752438280759524, "total_return": 0.7640633098611544, "turnover": 2.45250026100932, "n_trades": 1920}; daily ES=0.008893
BENCHMARK equal weight 2010-01-04..2025-12-31: {"cagr": 0.05958566470656579, "ann_vol": 0.08619977967738782, "sharpe": 0.7146932443209919, "sharpe_excess": 0.5705774790179047, "max_drawdown": -0.19864250985090237, "total_return": 1.5198762533357622, "turnover": 0.3538254865409377, "n_trades": 1920}; daily ES=0.012730
```

`backtest_results.md:15–29` 的整段原文与官方日志一致。样本内、样本外、全样本和同池等权基准的各项指标与日志末行 `RESULTS_JSON` 逐项一致。全样本 1,920 笔，样本内 1,200 笔，样本外 720 笔，符合 `backtest_results.md:9`。成交计数来自实际模拟份额变动产生的单只 ETF 买卖额，超过开盘组合价值的 `1e-10` 才计一笔。程序还要求各报告区间和基准均有模拟成交。`strategy.py:194–196`、`strategy.py:225–234`、`strategy.py:335–342`。

## 主要问题

1. **中｜固定存续 ETF 池。** 资产清单和全期完整历史条件使样本受幸存者偏差与事后选池影响。README 已披露此限制。同池等权基准也共享这项限制。`config.yaml:2–3`、`strategy.py:68–75`、`strategy.py:287–309`、`README.md:26–27`。
2. **中｜现金分配的可得时间与实际支付时间。** 历史快照只记录除息日及分配金额，缺少首次公开时间和修订记录。统一按除息日后 30 个日历日释放现金，可能与实际付款日有偏差，进而改变个别调仓的可用现金。`strategy.py:60–66`、`strategy.py:85–86`、`strategy.py:205–223`、`README.md:29`、`README.md:35`。
3. **中｜开盘成交假设。** 模型按各标的日线开盘价同时确定分数份额并记账，买卖摩擦按固定比例扣减。开盘价在开盘时才能观察，各标的开盘成交时刻也可能不同，因此模拟成交条件可能优于实际。README 已披露分数份额，并说明忽略税负、盘口深度和市场冲击。`strategy.py:181–199`、`strategy.py:225–232`、`README.md:28`、`README.md:43`。
4. **低｜没有用交易所日历校验每日覆盖。** 行情检查可以发现已返回日期上的单标的缺值。若供应商漏掉全池同一交易日，首尾日期及数值检查仍可通过，月底识别和按行计的成交滞后可能错位。官方首笔信号和成交日期相符。`strategy.py:68–75`、`strategy.py:140–146`。
5. **低｜策略 ID 多一个空格。** `config.yaml:1` 的 `632_` 后带空格，原样进入 `RESULTS_JSON`，与目录及结果文档标题的 ID 不同。指标一致，按字符串精确匹配的入库流程可能受影响。`strategy.py:332–342`、`backtest_results.md:1`、`backtest_results.md:29`。

## 数据与滞后

- 行情入口只有免费公开的 Yahoo Finance 美元日线。程序读取本地缓存，缓存缺失时通过 `yfinance.download` 取开盘、收盘、分红和可得的资本利得分配，使用 `auto_adjust=False` 和 `actions=True`。未见 CRSP、WRDS、PERMNO、任何付费接口、加密货币数据抓取或券商下单代码。本次只读检查副本缓存，所有配置列在缓存所列日期均有有效开收盘值，抓取时间与日志一致。`config.yaml:2–8`、`strategy.py:25–29`、`strategy.py:37–82`、`strategy.py:283–309`。[yfinance 数据来源说明](https://ranaroussi.github.io/yfinance/) · [下载参数](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 月末收盘形成信号，正整数滞后由配置校验，正式规格为下一交易日开盘成交。按缓存行情日期核对，2010-01-04 开盘的首笔成交对应 2009-12-31 收盘信号。手续费 2 bps 加滑点 3 bps，分别按每笔买入或卖出的绝对成交额从现金扣除，合计单边 5 bps。`config.yaml:22–26`、`strategy.py:140–144`、`strategy.py:181–199`、`strategy.py:225–231`、`strategy.py:266–268`、`strategy.py:299–309`、`README.md:28–29`。
- 样本内截至 2019-12-31，样本外从 2020-01-02 起。正式策略先跑一条连续持仓路径再按日期切分，每月用截至当时的窗口重新估计。代码中的参数对照仅计算样本内表现，正式结果直接使用默认配置。`README.md:37` 所述运行前固定规格的时间顺序，单凭本次日志和代码无法独立确认。BIL 收益仅进入夏普指标比较，等权基准沿用相同成交日及成本。`strategy.py:237–253`、`strategy.py:283–309`、`strategy.py:317–339`。
- 对照论文第 2 节式 (6)–(9) 和第 4.3 节，代码的多头 Softmax、L2 正则、CVaR 正部梯度和高斯噪声形式与论文吻合，README 列出的置信水平、正则、逆温度和步长也吻合。滚动联合历史情景、EWMA 过滤、小批抽样和迭代平均是已披露的扩展。论文数值实验使用模拟资产损失，结果不能作为本 ETF 回测样本外预测表现的证据。`strategy.py:89–108`、`strategy.py:111–137`、`strategy.py:148–174`、`README.md:7–13`。[论文原文](https://arxiv.org/pdf/2611.00578)

## 第二遍：滞后与幸存者偏差

- **滞后与标签。** `main` 先计算日收益并以 `shift(1)` 取前收，再把收益传给信号函数。历史冲击用本日更新前的协方差标准化，情景切片及重新缩放所用的协方差截至信号日收盘。优化只抽取窗内历史损失，未取未来收益标签。相邻行情日期的月份变化用于识别月末。目标写入滞后交易日，再用该日开盘行情模拟成交，未见同日收盘信号按同日收盘成交。价格无前填和后填，缺失数值会报错，资本利得字段的空值按零处理。`strategy.py:58–75`、`strategy.py:85–108`、`strategy.py:140–177`、`strategy.py:225–233`、`strategy.py:291–307`。
- **发布滞后。** 信号没有财报或宏观数据输入。现金分配以除息日进入日收益和旧仓应收，未到账时不进入开盘成交预算。Yahoo 快照没有逐事件首次发布时间，迟报或事后修订无法用现有记录还原。`strategy.py:60–66`、`strategy.py:85–86`、`strategy.py:213–228`、`README.md:35`。
- **幸存者偏差。** 固定清单中的 ETF 及 BIL 从 2008 年预热首日已有有效行情，未见用成立前填补的价格生成信号或成交。程序无退市、清盘或替换规则，也未按指数成分表选历史标的。可以在当时买卖这些已上市 ETF，但以今天仍存续且事后具有完整历史作为筛选条件，当时无法执行。`config.yaml:2–8`、`strategy.py:58–75`、`strategy.py:287–309`、`README.md:27`。

## 成交数量检查

**PASS。** `fill_at_open` 以旧份额乘成交日开盘价得到旧仓金额，加可用现金得到预算。二分求解的目标投资额覆盖按开盘价计的买卖摩擦，再以「目标投资额 × 目标权重 ÷ 成交日开盘价」求新份额。份额差乘同一开盘价得到成交额。调用时只传入旧仓、开盘价、可用现金、滞后目标权重和摩擦率。应收款不进入可用现金，成交日收盘价只在成交结束后用于估值，估值变量不回流到后续成交预算。未见以成交日收盘价或更晚价格求解份额、成交额或目标仓位。`strategy.py:181–199`、`strategy.py:213–233`。

## 参数敏感性

- 主要参数为 252 日情景窗、95% CVaR、60 日协方差预热、20 日 EWMA 半衰期、20% 对角收缩，以及 SGLD 的 L2 正则 `5e-5`、逆温度 `1e7`、步长 `5e-4`、每批 8 个抽样、40,000 步和最后 8,000 步平均、固定种子 632。执行参数包括月度调仓、1 个交易日滞后、2 bps 手续费、3 bps 滑点和 30 个日历日的现金分配到账假设。`config.yaml:9–29`、`strategy.py:95–108`、`strategy.py:140–174`。
- 官方日志只报告样本内敏感性，含默认规格及四项对照。半衰期为 16、20、24 日时，样本内夏普约 1.016–1.028，日度 ES 为 0.007158–0.007175，年化换手约 1.965–2.489。该局部范围内，风险表现接近，换手变化更明显。取消过滤后，夏普约 0.983、日度 ES 为 0.007330，换手约 1.005。摩擦加倍时，CAGR 从约 5.084% 降至 4.970%，夏普从约 1.023 降至 1.001。`strategy.py:317–329`、`codex_rerun_logs/rerun_20261127_185501.log:3–9`。
- 短窗口内进入尾部的历史观测有限，重复抽样无法增加独立观测。日志没有比较窗口、置信水平、收缩强度、优化器种子及步长等设置，也没有比较选池、成交延迟或分配到账规则。正式样本外夏普约 0.202、相对 BIL 的超额夏普约 −0.156、日度 ES 为 0.011085，表现较样本内退化，现有对照无法将退化归因于某一参数。本次仅用代码和官方日志判断，未追加敏感性试跑。`strategy.py:148–174`、`codex_rerun_logs/rerun_20261127_185501.log:3–12`。

## 建议

- 保留本次结果及其成本、到账和固定选池假设。后续用当时可获得的基金上市、清盘和历史报价信息预先定义资产池，并用交易所日历校验行情覆盖。
- 有公开公告和实际付款日期时，用相应日期核对现金分配的信号输入和到账。后续稳健性比较可优先覆盖情景窗、收缩强度、种子和开盘执行假设，参数比较限定在样本内。
- 统一配置和入库记录中的策略 ID，保留正式运行命令、退出状态和同一份日志的哈希。

# REVIEW（Codex 自审）— 778_a_krasnoselskii_mann_proximity_algorithm

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本审查在单独的 Codex 会话进行，策略副本由编排器提供。
- 审查时间：2026-11-27 19:52:23 CET（Europe/Oslo）
- 结论：PASS
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/778_a_krasnoselskii_mann_proximity_algorithm_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。按编排器记录于 2026-11-27 19:48:47 CET（Europe/Oslo）开始，耗时 8 秒，退出码 0，已回测。复用编排器的正式日志 `/workspace/codex_runs/quant_burn/review_runs/778_a_krasnoselskii_mann_proximity_algorithm_self/codex_rerun_logs/rerun_20261127_194903.log`，本会话未再次运行策略。实算 SHA-256 为 `96f5a0e62225694ed634181622c43ee28533e949ae87f7f7ff75c61db20cdb40`，与 `backtest_results.md:8` 一致。报告第 5、7 行登记的是原目录命令和路径，报告中的日志区块与复跑日志逐字节一致。

## 数字核对

`backtest_results.md:15–32` 完整复现正式日志，`RESULTS_JSON` 中各期策略及基准指标也与逐行输出一致。样本内 718 笔、样本外 379 笔，合计 1097 笔，与 `backtest_results.md:9` 一致。笔数按变动名义金额超过开盘组合净值阈值的标的累加，金额和笔数均来自实际模拟仓位变化（`strategy.py:193–209`、`strategy.py:219–230`、`strategy.py:249–250`、`strategy.py:322–325`）。以下为正式日志原文（第 10–17 行）。

```text
IS: {"cagr": 0.03878296038519258, "ann_vol": 0.030650554372855673, "sharpe": 1.2568182914467372, "sharpe_excess": 1.1205933576109879, "max_drawdown": -0.059251670471270446, "total_return": 0.46212961004845887, "turnover": 2.602035408480733, "n_trades": 718}
BENCHMARK IS (monthly equal weight): {"cagr": 0.05909936313680597, "ann_vol": 0.07371783629902336, "sharpe": 0.815846830761986, "sharpe_excess": 0.7585254389516801, "max_drawdown": -0.12092861065880312, "total_return": 0.7740720269116959, "turnover": 0.38905944702294964, "n_trades": 1440}
OOS: {"cagr": 0.023736127395302287, "ann_vol": 0.04695536643181808, "sharpe": 0.5230875465585484, "sharpe_excess": -0.03384616514891163, "max_drawdown": -0.10121669300913871, "total_return": 0.150711526712362, "turnover": 1.7415407735572113, "n_trades": 379}
BENCHMARK OOS (monthly equal weight): {"cagr": 0.06343783488597143, "ann_vol": 0.10363087399957872, "sharpe": 0.6455567568087828, "sharpe_excess": 0.39308098347490406, "max_drawdown": -0.19371843129855182, "total_return": 0.44493610663032235, "turnover": 0.30295113214588965, "n_trades": 864}
FULL: {"cagr": 0.0331184002443643, "ann_vol": 0.03759520373734422, "sharpe": 0.8854984046717257, "sharpe_excess": 0.5554483397394425, "max_drawdown": -0.10121669300913771, "total_return": 0.6824893958302323, "turnover": 2.2795637609994532, "n_trades": 1097}
BENCHMARK FULL (monthly equal weight): {"cagr": 0.06072313439573773, "ann_vol": 0.08614091761049335, "sharpe": 0.7275835464786894, "sharpe_excess": 0.5832755988812102, "max_drawdown": -0.19371843129855226, "total_return": 1.5634207274475407, "turnover": 0.3567902276306518, "n_trades": 2304}
SIGNAL_DIAGNOSTICS: 192 fills scheduled, annual expected return 0.013934 to 0.095540, 89 at lower bound, 0 at upper bound, 1 outside nominal band after feasibility adjustment
PARAM_COMBOS_TRIED: 7
```

## 主要问题

1. **中｜固定 ETF 池存在事后选池与幸存者偏差。** 池子在整个回测期固定，现有材料无法证明名单在预热期开始前已冻结。代码要求每只标的在全段已返回的日期均有有效行情，未处理清盘、合并或退市时的退出。README 已披露偏差。等权基准使用同一池子，比较结果也以该名单为前提（`config.yaml:2–7`、`strategy.py:84–96`、`strategy.py:261–283`、`strategy.py:311–313`、`README.md:27`）。
2. **中｜除息分配在到账前进入开盘持仓估值。** 隔夜因子为“当日开盘价 ÷（前收盘价 − 当日分配）”，在除息日把分配隐含计入再投资份额，并随旧仓进入调仓预算。代码未单列应收和支付日现金。这一总回报口径符合 README 的模拟说明，会改变含分配日的经济份额和同日可用预算。支付日与除息日应区别对待（`strategy.py:99–113`、`strategy.py:193–205`、`strategy.py:219–226`、`README.md:24,33`）。[State Street 分配说明](https://www.ssga.com/us/en/individual/resources/documents/etf-dividend-distributions)
3. **中｜样本外风险调整优势减弱。** 策略样本外 CAGR 为 2.37%，等权基准为 6.34%。相对 BIL 的超额 Sharpe 从样本内 1.121 降至样本外 −0.034，样本外等权基准为 0.393。策略样本外最大回撤较小（−10.12% 对 −19.37%）。代码按日期拆分同一连续净值路径，样本外承接样本内头寸。六项变体只用样本内数据，正式运行继续采用默认配置。README 说明了设置顺序，材料未记录策略设计阶段对保留期的访问历史（`strategy.py:284`、`strategy.py:288–320`、`README.md:26`、`backtest_results.md:24–29`）。
4. **低｜交易日历校验有缺口。** 行情检查覆盖首尾、排序及已有日期上的逐标的价格，月度检查覆盖整月。若数据源共同漏掉某个交易日，代码可能把较早的收盘误作月末，或把较晚的开盘记作下一交易时段。本次使用缓存内的日期，未逐日与交易所日历对表（`strategy.py:84–96`、`strategy.py:163–186`）。

## 数据与滞后

- 执行路径仅使用 yfinance 访问 Yahoo Finance 免费公开日线及公司行动，或读取同格式缓存。配置只包含美国上市的 ETF／交易所交易产品，BIL 兼作短债配置和超额 Sharpe 的比较基准。源码中未见 CRSP、WRDS、PERMNO、加密资产数据请求、付费数据接口、券商接口或下单代码（`config.yaml:2–3`、`strategy.py:23–27`、`strategy.py:36–70`、`strategy.py:193–230`、`strategy.py:261–283`）。[Yahoo Finance 历史数据说明](https://help.yahoo.com/kb/SLN2311.html)
- 月末信号只用截至该日收盘的月度总回报，默认下一交易日开盘按市值模拟成交。单边 2 bps 费用、3 bps 滑点按买卖名义额扣减，现金预算包含摩擦。README 披露了固定滑点、按开盘价成交和允许碎股等假设，未模拟开盘冲击或成交容量（`config.yaml:11–13`、`strategy.py:163–186`、`strategy.py:193–226`、`strategy.py:254–257`、`README.md:23–25,33`）。
- 对照论文式（7）及第 4、6 节，README 的模型描述与代码一致。论文使用 Krasnoselskii–Mann 近端迭代和 French 月度研究组合。实现采用 ETF，并将收益区间改为算术年化，按当期可行范围调整。纯多头满仓下 L1 项恒定，代码用 SLSQP 解带收益区间和权重上限的方差最小化问题（`strategy.py:116–160`、`README.md:5–9,15–18`）。[原论文](https://arxiv.org/pdf/2409.13608)

## 第二遍：滞后与幸存者偏差

- **时序和标签。** 单独重读主入口至执行路径。`cumprod` 与 `pct_change(fill_method=None)` 只用当期及过去值，滚动窗口止于月末信号行。成交索引为 `signal_row + lag` 且配置校验 `lag >= 1`，未见同收盘成交或未来收益标签。行情未前填或后填，缺失报价报错，只有公司行动空值按零处理。由缓存日期核对，2019-12-31 收盘信号对应 2020-01-02 开盘（`strategy.py:62–68`、`strategy.py:84–113`、`strategy.py:163–186`、`strategy.py:268–280`、`strategy.py:309–310`、`config.yaml:6,11`）。
- **发布时间。** 无财报或宏观序列。收盘行情在下一交易时段才影响成交，BIL 的当日收益用于事后绩效计算。持仓开盘估值依赖当日生效的分配金额，假定开盘前已公布。缓存只有事后快照和拉取时间，无法逐条核实公告首发时点或历史修订。拆分后的价格和每份分配若按同一比例调整，比值中的后续拆分比例会抵消（`strategy.py:39–47`、`strategy.py:65–76`、`strategy.py:99–113`、`strategy.py:233–246`、`strategy.py:278–283`、`README.md:23–24,33`）。[Yahoo Finance 复权说明](https://help.yahoo.com/kb/SLN28256.html)
- **存续与可选性。** 缓存中各标的自 2007-07-02 首个观测日起均有有效开收盘价，预热及实测段未靠填值生成上市前行情。策略直接持有固定基金，未用事后指数成分反推股票池。固定下来的名单当时即有行情，但入池规则缺少可复建的历史候选集，当前存续名单无法覆盖已清盘基金（`config.yaml:2–7`、`strategy.py:62–64`、`strategy.py:84–96`、`strategy.py:261–279`、`README.md:27`）。[BIL 发行方上市资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 先用前收盘、当日开盘和当日已生效分配将旧仓推进到开盘估值，叠加现金得到预算。`resize_at_open` 用滞后目标权重求扣费后可投资净额，再以“目标权重 × 净额”确定新仓名义金额。按模拟的总回报记账口径，“新仓名义金额 − 开盘旧仓名义金额”除以当日开盘价，即为带方向的成交份额。模拟在这一步结束后才乘当日“收盘价 ÷ 开盘价”记账。成交数量和剩余现金的计算均未使用成交日收盘价或其后价格（`strategy.py:99–113`、`strategy.py:175–186`、`strategy.py:193–209`、`strategy.py:219–229`）。

## 参数敏感性

- 主参数为月度调仓、18 个月均值和协方差回看、年化预期收益区间 3%–10%、单只目标上限 35%、延迟 1 个交易时段、单边费用和滑点 2＋3 bps，以及固定资产池（`config.yaml:2–17`、`strategy.py:116–147`、`strategy.py:163–186`）。仅使用正式日志的默认值与六项样本内对照，未加跑或选参（`strategy.py:288–310`、正式日志第 3–10、16–17 行）。
- 默认样本内 CAGR 为 3.88%，Sharpe 为 1.257。收益区间移至 2%–9% 和 4%–11% 时，CAGR 分别为 3.51% 和 4.15%，Sharpe 分别为 1.229 和 1.225，最大回撤分别为 −4.08% 和 −7.84%。正式全段诊断有 89 次触及下限、0 次触及上限、1 次按可行性调整后超出名义区间。两端同步移动的试验无法单独量化下限的影响，但触界次数表明下限对权重有实质影响（正式日志第 4–5、10、16 行）。
- 15、21 个月窗口的样本内 Sharpe 分别为 1.221、1.264，邻近回看对该指标的影响有限。成本和滑点各升至 10 bps 时，CAGR 降至 3.47%，Sharpe 降至 1.127。取消收益区间后 Sharpe 为 1.222，年化双边换手由 2.60 倍降至 1.78 倍，回撤由 −5.93% 收窄至 −4.19%。局部样本内结果显示收益约束和摩擦对换手、回撤及净表现有影响。日志没有覆盖权重上限、执行滞后及资产池的替代设定（正式日志第 6–10 行、`strategy.py:288–307`）。

## 建议

按已回测状态入库，引用结果时注明固定名单及样本外超额 Sharpe。后续如需提高复现精度，保存可追溯到历史时点的 ETF 入池规则、交易日历及分配公告与支付记录，在持仓账本中区分应收款和可支用现金。若扩展敏感性检查，预先确定权重上限或执行滞后的变体，并用样本内数据作选择。

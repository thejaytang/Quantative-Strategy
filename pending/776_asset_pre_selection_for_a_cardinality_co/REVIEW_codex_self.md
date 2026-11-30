# REVIEW（Codex 自审）— 776_asset_pre_selection_for_a_cardinality_co
- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-27 19:52:25 CET（Europe/Oslo）
- 结论：PASS
- 复跑：沿用编排器的官方复跑。本会话核对日志与代码，未另启回测。编排器记录的命令为 `cd /workspace/codex_runs/quant_burn/review_runs/776_asset_pre_selection_for_a_cardinality_co_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，2026-11-27 19:47:38 CET（Europe/Oslo）开始，耗时 5 秒，退出码 0。日志为 `/workspace/codex_runs/quant_burn/review_runs/776_asset_pre_selection_for_a_cardinality_co_self/codex_rerun_logs/rerun_20261127_194835.log`，实算 SHA-256 为 `b21c974c62d92f0bcd4f0eb1f8a3b67ddb4597ef18a7417f8bbfdeae5f8c3676`。摘要和全部日志正文与 `backtest_results.md:8,14–30` 一致。结果文件第 5、7 行保留原目录的命令及日志路径，复跑路径据编排器记录。

## 数字核对

```text
DATA_FETCHED_AT: 2026-11-27T18:43:54+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-normalized prices and explicit ex-date distributions
ROBUSTNESS (IS only)
cardinality_4: {"cagr": 0.14646771412888748, "ann_vol": 0.15780504215771116, "sharpe": 0.9454129065743704, "sharpe_excess": 0.9472864125363142, "max_drawdown": -0.19170739862256236, "total_return": 1.431374673190743, "turnover": 0.46765206173403184, "n_trades": 54, "active_return_annualized": -0.0017633190247966246, "tracking_rmse_annualized": 0.024287971109612973}
cardinality_6: {"cagr": 0.1481077113469913, "ann_vol": 0.15191958010346088, "sharpe": 0.9854448746539562, "sharpe_excess": 0.9873261542355449, "max_drawdown": -0.1901413969947301, "total_return": 1.4540709837966608, "turnover": 0.30380861803715054, "n_trades": 79, "active_return_annualized": -0.0012458710306726749, "tracking_rmse_annualized": 0.013007688714081209}
plain_tracking: {"cagr": 0.14826615516959052, "ann_vol": 0.15611876371415218, "sharpe": 0.9639783528203221, "sharpe_excess": 0.9658263492271136, "max_drawdown": -0.20388444159697017, "total_return": 1.4562731899793384, "turnover": 0.5360183094228022, "n_trades": 68, "active_return_annualized": -0.0004591339136958972, "tracking_rmse_annualized": 0.018209512104570905}
double_friction: {"cagr": 0.1478360840370634, "ann_vol": 0.15607808031225276, "sharpe": 0.9617878090572817, "sharpe_excess": 0.9636348201579992, "max_drawdown": -0.20383837419151307, "total_return": 1.450299530569437, "turnover": 0.5286847015913265, "n_trades": 68, "active_return_annualized": -0.0008402476978213339, "tracking_rmse_annualized": 0.01808712857066809}
IS: {"cagr": 0.14825962401670778, "ann_vol": 0.1560842270576365, "sharpe": 0.964120633487255, "sharpe_excess": 0.9659649814315102, "max_drawdown": -0.20379103893294181, "total_return": 1.456182380639763, "turnover": 0.5289330291768076, "n_trades": 68, "active_return_annualized": -0.00047021873503231366, "tracking_rmse_annualized": 0.018085139499306156}
OOS: {"cagr": 0.1374899104037619, "ann_vol": 0.1863995095503446, "sharpe": 0.784854414211029, "sharpe_excess": 0.7007744988572651, "max_drawdown": -0.3191055928199801, "total_return": 1.4589223561922355, "turnover": 0.43394320837212635, "n_trades": 75, "active_return_annualized": 0.0027862237081758886, "tracking_rmse_annualized": 0.023757665873369496}
FULL: {"cagr": 0.14266876329505207, "ann_vol": 0.1724276301752061, "sharpe": 0.8601584154501618, "sharpe_excess": 0.8139680892840818, "max_drawdown": -0.3191055928199801, "total_return": 5.039561766640565, "turnover": 0.4797328865587267, "n_trades": 143, "active_return_annualized": 0.0012164612826387976, "tracking_rmse_annualized": 0.021213448638494743}
BENCHMARK (SPY): {"cagr": 0.14128061146492654, "ann_vol": 0.17208143076996002, "sharpe": 0.8545194411540026, "sharpe_excess": 0.808232038886917, "max_drawdown": -0.3369981365621447, "total_return": 4.941374668496268, "turnover": 0.07410938735399351, "n_trades": 1}
EXECUTION_CHECK: 27 scheduled fills, minimum available cash 0
LOOK_AHEAD_CHECK: signal lag enforced, ex-date recognition and delayed cash, independent IS replay matched
PARAM_COMBOS_TRIED: 5
RESULTS_JSON: {"strategy": "776_ asset_pre_selection_for_a_cardinality_co", "data_range": {"start": "2010-07-01", "end": "2023-12-29"}, "is": {"cagr": 0.14825962401670778, "ann_vol": 0.1560842270576365, "sharpe": 0.964120633487255, "sharpe_excess": 0.9659649814315102, "max_drawdown": -0.20379103893294181, "total_return": 1.456182380639763, "turnover": 0.5289330291768076, "n_trades": 68}, "oos": {"cagr": 0.1374899104037619, "ann_vol": 0.1863995095503446, "sharpe": 0.784854414211029, "sharpe_excess": 0.7007744988572651, "max_drawdown": -0.3191055928199801, "total_return": 1.4589223561922355, "turnover": 0.43394320837212635, "n_trades": 75}, "full": {"cagr": 0.14266876329505207, "ann_vol": 0.1724276301752061, "sharpe": 0.8601584154501618, "sharpe_excess": 0.8139680892840818, "max_drawdown": -0.3191055928199801, "total_return": 5.039561766640565, "turnover": 0.4797328865587267, "n_trades": 143}, "benchmark": {"cagr": 0.14128061146492654, "ann_vol": 0.17208143076996002, "sharpe": 0.8545194411540026, "sharpe_excess": 0.808232038886917, "max_drawdown": -0.3369981365621447, "total_return": 4.941374668496268, "turnover": 0.07410938735399351, "n_trades": 1}}
```

逐字节比对通过。结果文件所附日志与复跑日志、审查副本中留存的 `logs/run_20261127_194738.log` 一致。逐项核对 `IS`、`OOS`、`FULL` 和 `BENCHMARK (SPY)` 与 `RESULTS_JSON` 的共有字段，数值均相同。两项跟踪诊断列在分段日志中。全样本 143 笔净买卖等于 IS 68 笔加 OOS 75 笔。27 是排定的调仓次数。模拟计算份额变化、扣减交易成本并更新现金，超过浮点容差的单基金净买卖计一笔，两个分段都含实际的模拟成交（`strategy.py:212–233,346–353,364–373`）。

## 主要问题

1. **严重度 中｜XLF 实物分派采用近似。** 2016 年 XLF 向持有人分派 XLRE。副本行情在 XLF 的 `Stock Splits` 字段记录该事件，程序沿用归一价格，未将 XLRE 份额记入持仓。若当时持有 XLF，这种处理会改变分派后的行业敞口及收益路径。README 已披露该近似，官方日志未列出当期持仓，影响未量化（`strategy.py:78–93,250–272`，`README.md:30`）。[SEC 收录的基金说明](https://www.sec.gov/Archives/edgar/data/1064641/000119312516698468/filename1.htm)
2. **严重度 中｜基金池与报价中断处理限制外推。** 配置列举的是延续至样本末的同一家族基金。模拟遇到持有基金缺失收盘价或调仓所需开盘价会直接报错，缺少退市清算、停牌和替换规则。本次缓存中所列基金自首次有开收盘价起至样本末无此类缺价，但固定名单无法检验会退出的基金（`config.yaml:10–22`，`strategy.py:180–183,207–211,268–271`）。
3. **严重度 中｜历史数据版本及分派到账时间有假设。** 缓存只有整体抓取时间。分派金额按除息日计入应收，固定延后 30 个自然日，于其后首个报价日释放现金，到账日与真实支付日可能不同。回放一致性只覆盖同一份历史快照的程序逻辑，无法追溯当时数据的首次发布时间或后续修订（`strategy.py:54–62,90–93,242,250–272,326–350`，`README.md:29–30`）。
4. **严重度 低｜SPY 的绩效与跟踪诊断使用不同口径。** `BENCHMARK (SPY)` 首日扣买入摩擦，后续按日总回报复利。年化平均收益差及跟踪 RMSE 使用未扣建仓摩擦的 SPY 参考序列。策略本身则将分派列作现金应收，到账后可供调仓。用表中两个 CAGR 相减，所得也不同于日收益差的年化均值（`strategy.py:280–284,295,306–311,355–369`，`README.md:27,36`）。
5. **严重度 低｜策略标识含多余空格。** 配置及 `RESULTS_JSON` 的策略标识在 `776_` 后多一个空格，与目录和结果标题不一致。按字符串关联记录时会产生不同键值（`config.yaml:1`，`strategy.py:360–362`，`backtest_results.md:1,29`）。

论文的无截距后向 OLS、按绝对 t 统计量剔除及两阶段目标函数与实现一致。README 说明了 SPY 与行业 ETF 总回报、SLSQP、允许零权重以及开盘摩擦等改写，均与代码相符。论文个股实验用标普价格指数、各期指数成员与研究期行情覆盖，其结果不能直接与本回测比较（`strategy.py:109–148,165,185–192,199–204,316–321`，`README.md:9–14`）。[论文第 3–5 节](https://arxiv.org/pdf/2503.18609v1)

## 数据与滞后

- 行情只有 Yahoo Finance 的免费公开 ETF 日线及其公司行动，来自本地缓存或 `yfinance.download`。品种是 Select Sector SPDR 行业 ETF、SPY 和 BIL。BIL 只用于超额夏普的参考收益。程序无 CRSP、WRDS、PERMNO、付费行情接口、加密资产下载、券商 API 或发送订单的路径（`strategy.py:23–27,49–71,355–369`，`config.yaml:7–22`）。[yfinance 项目文档](https://ranaroussi.github.io/yfinance/)
- 正式区间为 2010-07-01 至 2023-12-29。IS 截至 2016-12-30，OOS 从 2017-01-03 起延续原仓位与应收分派。四个变体只在截断的 IS 数据上运行，默认配置直接用于连续回测。程序逐日比较独立截断的默认 IS 与连续路径的 IS 部分。此检查能确认本次实现的截断一致性，配置与论文方法的研究选择是否事先锁定则无法从日志判定（`config.yaml:3–6,24–43`，`strategy.py:326–353`，`README.md:27,32`）。
- 按 6 月及 12 月末收盘得到信号，默认下一交易日开盘成交。每边按 2 bps 手续费与 5 bps 滑点合成乘数，买卖分别计入现金。README 披露碎股、固定摩擦以及省略额外市场冲击和税费。模型允许开盘卖出款立即支持同期买入（`config.yaml:28–32`，`strategy.py:166–175,199–230,258–264`，`README.md:29–31,38`）。

## 第二遍：滞后与幸存者偏差

- **时序。** 从 `main` 沿 `allocation_schedule → simulate → rebalance` 重读。收益用当日收盘及除息金额除以前收，回归的目标序列与解释变量都截于信号行。信号为月界前一行，按配置滞后一行后取开盘价，执行时再次核对间隔。成交日收盘仅在调仓之后用于当日估值。全程无价格前填或回填，缺价使该基金不符合拟合条件或使所需成交、估值报错。日历取自行情日期，整日缺失不能靠现有检查识别；默认半年调仓对应可事前安排的交易日历规则（`strategy.py:74–88,165–193,207–211,250–275,319–321`，`config.yaml:28–29`）。
- **发布。** 输入无财报或宏观标签。以除息日已知金额及收盘行情能在下一开盘前获得为假设。成交日除息权益按上一收盘持有份额计，排在成交后入应收，后续按固定延迟释放，故当天除息金额不为当天买入提供资金。拆股归一在统一尺度下通过收益比和金额运算抵消，供应商修订以及 XLF 的特殊分派近似仍是限制（`strategy.py:57–62,81–93,212–219,250–272,319–321`，`README.md:29–30`）。
- **基金资格。** XLRE、XLC 必须在拟合起始基准价日已经成立并有截至信号日的连续收益，成立前无报价不得入选。核对发行人资料与副本缓存，二者首笔完整开收盘报价均在各自成立日之后。各期依据发行及已积累行情即可应用此资格规则，代码无事后个股指数成分表，也无要求基金在信号后仍有报价的逐期筛选。导入时要求固定名单各基金全区间至少出现过一组有效开收盘，仅作为整次运行的覆盖检查。固定名单的幸存范围与缺失退市流程仍然限制结论（`config.yaml:10–22`，`strategy.py:49–51,81–88,174–193,207–211,268–271`）。[State Street 的 XLRE 基金资料](https://www.ssga.com/us/en/individual/etfs/state-street-real-estate-select-sector-spdr-etf-xlre) · [State Street 的 XLC 基金资料](https://www.ssga.com/us/en/individual/etfs/state-street-communication-services-select-sector-spdr-etf-xlc)

## 成交数量检查

**通过。** `simulate` 在调仓前只把到达模拟结算日的旧应收转成现金，随后将成交日的 `open_prices[row]` 传给 `rebalance`。后者按开盘价给旧份额估值，用同一开盘价把目标金额换成新份额，并按开盘买卖名义金额、手续费和滑点二分求得可负担的总目标金额。因此净成交份额、成交名义金额和剩余可用现金均由信号权重、已有份额、已到账现金与开盘价确定。收盘价及按其计算的净值在成交后进入收益统计，不回流到当次份额计算（`strategy.py:207–233,250–276`）。

## 参数敏感性

默认窗口 754 个交易日，持仓上限五只，年化增强目标 2%，平均误差平方惩罚系数 5，半年调仓，滞后一交易日开盘成交。其他主要假设包括每边 2 bps 手续费、5 bps 滑点和 30 个自然日分派延迟（`config.yaml:24–43`）。以下仅用官方日志的 IS 对照，未另做探查。

- 持仓上限四只、默认五只和六只的 IS 年化跟踪 RMSE 分别约为 2.43%、1.81%、1.30%，对应日志第 4、8、5 行。跟踪质量对上限敏感，CAGR 的变化相对小。OLS 每次剔除一个候选，再由单起点 SLSQP 求权重，候选相关性或窗口变动可能改变入选集合及解（`strategy.py:109–148,174–192`）。
- 增强目标归零时，IS CAGR 和年化平均收益差与默认结果接近。默认与归零两组对 SPY 的 IS 年化平均收益差均为负。日志支持将 2% 理解为拟合目标，未显示该设定带来稳定增强（日志第 6、8 行，`strategy.py:165,186,306–311`）。双倍摩擦拉低 IS CAGR 和年化平均收益差，跟踪 RMSE 变化很小。该对照不能量化未建模的冲击成本（日志第 7、8 行）。
- 官方日志没有单独改变窗口、均值惩罚、调仓频率、执行滞后或分派延迟。这些参数的稳健性尚无量化依据。OOS 的默认结果用于报告，无据用其挑选参数（`config.yaml:24–43`，`strategy.py:326–350`）。

## 建议

- 修正策略标识空格，并在结果文件明确标注 SPY 绩效行与跟踪诊断的建仓成本口径。
- 如要扩展到更广的基金池，先建立按日期可追溯的上市和退出记录，补充停牌、清算与交易日历检查。对本基金池优先核对 XLF 实物分派、普通分派的公告和支付日期及行情快照。
- 后续如需调整参数，先在 IS 预先限定小范围，优先检查持仓上限与窗口，再固定配置交给预留 OOS 评价。

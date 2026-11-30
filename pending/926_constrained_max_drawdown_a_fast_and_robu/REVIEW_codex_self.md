# REVIEW（Codex 自审）— 926_constrained_max_drawdown_a_fast_and_robu

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话只审查策略副本，策略代码由另一会话编写。
- 审查时间：2026-11-28 08:08:33 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器的正式运行记录。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/926_constrained_max_drawdown_a_fast_and_robu_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，开始于 2026-11-28 06:18:35 CET（Europe/Oslo），耗时 11 秒，退出码 0，状态为已回测。本会话未启动第二次全样本运行。
- 复跑日志：`/workspace/codex_runs/quant_burn/review_runs/926_constrained_max_drawdown_a_fast_and_robu_self/codex_rerun_logs/rerun_20261128_061856.log`。实算 SHA-256 为 `fe0b209f43371fe2e1109301d49c256637a35ef79d6155222826a0b54b743b99`，与 `backtest_results.md:8` 一致。结果页使用原策略目录的命令及日志路径（`backtest_results.md:5`、`backtest_results.md:7`），上述命令及路径按编排器提供的复跑记录填写。审查副本内两份日志的字节完全一致，结果页日志块也逐字节一致。

## 数字核对

结果页的全样本成交笔数与日志一致。IS 为 541 笔，OOS 为 335 笔，全样本为 876 笔。代码按实际改变的标的名义金额计数，包含首次建仓，并要求 IS、OOS 均有模拟成交（`strategy.py:237`、`strategy.py:243`、`strategy.py:367`）。逐项核对了独立指标行与 `RESULTS_JSON` 中重复的字段，并核对 IS、OOS 累计收益复利衔接至全样本。以下为正式日志原文。

```text
DATA_FETCHED_AT: 2026-11-28T05:15:31+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust=False, split-normalized open/close, ex-date open reinvestment
ROBUSTNESS IS_ONLY
LOOKBACK_210: {"cagr": 0.05512232984165388, "ann_vol": 0.06386922714385415, "sharpe": 0.8721227254912851, "sharpe_excess": 0.8329161731211929, "max_drawdown": -0.10632061657815228, "total_return": 0.7086702437649599, "turnover": 4.940801004376972, "n_trades": 548}
LOOKBACK_294: {"cagr": 0.048712123361946746, "ann_vol": 0.06419185562563459, "sharpe": 0.7731058369078543, "sharpe_excess": 0.7341578464130593, "max_drawdown": -0.10632061657815184, "total_return": 0.607811046676406, "turnover": 4.025198947412714, "n_trades": 527}
MIN_WEIGHT_0.04: {"cagr": 0.051890450150124945, "ann_vol": 0.06349237055829288, "sharpe": 0.8285885754905247, "sharpe_excess": 0.789186645951048, "max_drawdown": -0.09902675551095796, "total_return": 0.6571292552094885, "turnover": 4.530877274434417, "n_trades": 546}
MIN_WEIGHT_0.06: {"cagr": 0.05122886100299895, "ann_vol": 0.06377294997465786, "sharpe": 0.8153590022131003, "sharpe_excess": 0.7760341153978858, "max_drawdown": -0.10601053736069554, "total_return": 0.6467525936678213, "turnover": 4.590872590520351, "n_trades": 537}
HIGHER_COST: {"cagr": 0.04670258994873522, "ann_vol": 0.06384814568592041, "sharpe": 0.7468797307170754, "sharpe_excess": 0.7078285041630116, "max_drawdown": -0.10752190809472495, "total_return": 0.5773146327479199, "turnover": 4.571316550150074, "n_trades": 541}
PARAM_COMBOS_TRIED: 6
LOOK_AHEAD_CHECK: prior-close windows, lagged fills, ex-date actions, and IS-only sensitivity
IS: {"cagr": 0.05053969329412533, "ann_vol": 0.0637991429541477, "sharpe": 0.8047690579331964, "sharpe_excess": 0.7655283267924472, "max_drawdown": -0.1063206165781595, "total_return": 0.6360055878829032, "turnover": 4.57281407752956, "n_trades": 541}
BENCHMARK IS (SPY): {"cagr": 0.12990461432665157, "ann_vol": 0.16463001057455331, "sharpe": 0.8244404362748458, "sharpe_excess": 0.8089150344906578, "max_drawdown": -0.27131700309354934, "total_return": 2.385134189994052, "turnover": 0.10007891937642253, "n_trades": 1}
OOS: {"cagr": 0.05131225804846351, "ann_vol": 0.0822112460247711, "sharpe": 0.6498672069815693, "sharpe_excess": 0.3425603374482776, "max_drawdown": -0.24932909785891721, "total_return": 0.41832954406021483, "turnover": 3.8179938455804376, "n_trades": 335}
BENCHMARK OOS (SPY): {"cagr": 0.17223969091307634, "ann_vol": 0.19775918282342786, "sharpe": 0.9029575953567756, "sharpe_excess": 0.7749890788098692, "max_drawdown": -0.33722737548691084, "total_return": 2.0340271018741745, "turnover": 0.0, "n_trades": 0}
FULL: {"cagr": 0.05085761188679849, "ann_vol": 0.07194122567732433, "sharpe": 0.7256043004607793, "sharpe_excess": 0.5609825534058136, "max_drawdown": -0.24932909785891733, "total_return": 1.3203950595419176, "turnover": 4.262130352499052, "n_trades": 876}
BENCHMARK FULL (SPY): {"cagr": 0.14714135881960644, "ann_vol": 0.17899255571597059, "sharpe": 0.8567997618019759, "sharpe_excess": 0.7902693156942798, "max_drawdown": -0.33722737548691073, "total_return": 9.270588875922774, "turnover": 0.05888647360876499, "n_trades": 1}
RESULTS_JSON: {"strategy": "926_ constrained_max_drawdown_a_fast_and_robu", "data_range": {"start": "2009-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.05053969329412533, "ann_vol": 0.0637991429541477, "sharpe": 0.8047690579331964, "sharpe_excess": 0.7655283267924472, "max_drawdown": -0.1063206165781595, "total_return": 0.6360055878829032, "turnover": 4.57281407752956, "n_trades": 541}, "oos": {"cagr": 0.05131225804846351, "ann_vol": 0.0822112460247711, "sharpe": 0.6498672069815693, "sharpe_excess": 0.3425603374482776, "max_drawdown": -0.24932909785891721, "total_return": 0.41832954406021483, "turnover": 3.8179938455804376, "n_trades": 335}, "full": {"cagr": 0.05085761188679849, "ann_vol": 0.07194122567732433, "sharpe": 0.7256043004607793, "sharpe_excess": 0.5609825534058136, "max_drawdown": -0.24932909785891733, "total_return": 1.3203950595419176, "turnover": 4.262130352499052, "n_trades": 876}, "benchmark": {"cagr": 0.14714135881960644, "ann_vol": 0.17899255571597059, "sharpe": 0.8567997618019759, "sharpe_excess": 0.7902693156942798, "max_drawdown": -0.33722737548691073, "total_return": 9.270588875922774, "turnover": 0.05888647360876499, "n_trades": 1}}
```

## 主要问题

1. **中｜资产池有存续及事后选择偏差。** 八只 ETF 以硬编码名单进入全期拟合。名单由事后仍存续的基金构成，代码没有期初可复现的候选规则、纳入历史已退市基金的机制或退出清算规则。README 已披露，收益和回撤只能解释为该名单条件下的历史结果。参见 `config.yaml:2`、`strategy.py:139`、`strategy.py:300`、`strategy.py:337`、`README.md:49`。
2. **中｜除息金额提前计入开盘资金。** 前收持仓按含当日分配的开盘价值进入调仓资金，等价于除息日开盘即再投资。缓存中的 2025-12-01 是调仓日，IEF、TLT 和 LQD 当日均有分配记录。模型假设开盘前已知金额，并允许在实际到账前把分配计入资金。当前快照只有事件日，无法逐笔确认历史公告时点。参见 `strategy.py:146`、`strategy.py:155`、`strategy.py:225`、`strategy.py:254`、`README.md:40`、`README.md:51`、`README.md:52`。[iShares 公告与派付日期说明](https://www.ishares.com/us/literature/shareholder-letters/isharesandblackrocketfsdistributionschedule.pdf)
3. **中｜回顾性样本外和理想化开盘成交。** OOS 由 2018-12-31 划界，正式运行连续承接仓位和现金，五项敏感性计算在 IS 截断，代码中没有用敏感性或 OOS 结果重选官方参数。研究设计晚于历史测试期，代码层隔离无法排除事后选择资产或规则。开盘模型允许碎股和同开盘卖出融资，并假定各标的都能按所用开盘价成交。固定费率未覆盖成交量约束、市场冲击、税费或资金交收时滞。参见 `config.yaml:5`、`strategy.py:339`、`strategy.py:350`、`strategy.py:359`、`README.md:25`、`README.md:50`、`README.md:52`。[NYSE 开盘竞价规则](https://www.nyse.com/trade/trading-information)
4. **低｜交易日历不能识别全体缺报价。** 日历由 SPY 开盘记录生成，缺单只标的开盘或收盘会报错，若所有标的同日均缺记录或开盘价则可能跳过该交易日，进而改变月首成交日或实际滞后。本次快照所含日期的开盘及收盘价均完整。参见 `strategy.py:129`、`strategy.py:141`、`strategy.py:202`。
5. **低｜文档和日志可追溯性。** `README.md:44` 描述的反事实及拆股检查在现有正式日志中没有独立输出，`strategy.py:371` 的 `LOOK_AHEAD_CHECK` 是固定说明文字。另有标识空格差异，`config.yaml:1` 和 `README.md:1` 在 `926_` 后有空格，机器输出原样保留配置值（`strategy.py:376`），目录和结果页标题使用无空格标识（`backtest_results.md:1`）。

实现与论文模型 6 的最差单日收益、满投资和入选权重上下限相符。滚动等权收益门槛、ETF 月度执行和样本区间是 README 已披露的改编。回测指标 `max_drawdown` 按累计净值峰谷计算。Riskfolio-Lib 的 `WR` 与代码目标相近，`MDD` 约束累计回撤。NMOF 的 `maxMinR` 线性规划分支包含最差情景和最低均值约束，其个股上下界设置被注释。参见 `README.md:9`、`README.md:11`、`README.md:15`、`README.md:16`、`strategy.py:158`、`strategy.py:179`、`strategy.py:284`。[论文第 2.5–3 节](https://arxiv.org/html/2401.02601#S2.SS6) · [Riskfolio-Lib 源码](https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/riskfolio/src/Portfolio.py) · [NMOF 源码](https://raw.githubusercontent.com/cran/NMOF/master/R/portfolio.R)

## 数据与滞后

- 策略的数据入口仅为 Yahoo Finance 免费公开的 ETF 日线、公司行动及其本地 CSV 快照。网络路径通过 `yfinance` 限于 Yahoo Finance HTTPS 域名，实际读取的是配置内的 ETF。代码无 CRSP、WRDS、PERMNO、加密货币下载、付费 API、券商 API 或真实订单路径。SPY 为基准，BIL 仅用于事后超额 Sharpe。参见 `config.yaml:2`、`strategy.py:58`、`strategy.py:88`、`strategy.py:283`、`strategy.py:335`。[Yahoo Finance 公开历史行情](https://finance.yahoo.com/quote/SPY/history/?p=SPY)
- 配置设一个交易日滞后。月首的目标窗口终止于前一交易日，成交按月首开盘模拟。IS 截至 2018-12-31，OOS 的权重按每次成交前的滚动窗口更新。代码没有宏观数据、财报或日后标签。日收盘价以收盘后可知处理，公司行动时点依赖除息金额开盘前已公开的假设。参见 `config.yaml:7`、`config.yaml:17`、`strategy.py:199`、`strategy.py:213`、`strategy.py:339`、`strategy.py:359`。
- 买卖两侧均按成交绝对金额扣除 3 bps 成本和 5 bps 滑点，合计 8 bps。滑点通过费用扣减体现，成交报价取开盘价。换手按开盘成交前总资产归一化并年化。基准从同一首次开盘开始承担建仓费用，随后持有。参见 `config.yaml:18`、`strategy.py:231`、`strategy.py:240`、`strategy.py:286`、`strategy.py:308`、`strategy.py:363`、`README.md:25`、`README.md:27`。

## 第二遍：滞后与幸存者偏差

- **滞后。** 重新沿行情、收益窗口、目标到成交的路径检查。组合目标只看截至前一交易日的历史情景，无未来标签或同日收盘信号按同一收盘价成交。价格缺失报错，不向前或向后填补报价。唯一的 `fillna(0.0)` 作用于资本利得分配列。统一拆股尺度在历史价格和分配比值中相消，`Adj Close` 不参与计算。当日收盘回报在开盘成交后才用于估值。公司行动的逐时点发布日期仍是资料缺口，需保留第二项的开盘可知假设。参见 `strategy.py:139`、`strategy.py:148`、`strategy.py:155`、`strategy.py:208`、`strategy.py:213`、`strategy.py:253`、`strategy.py:335`。
- **幸存者偏差。** 缓存中八只 ETF 与 BIL 在预载起点 2007-06-01 已有开、收盘价，报价覆盖至 2025-12-31，未见上市前填价或样本内退市被模拟继续持有。执行直接使用 ETF 自身价格，不按今天的指数成分重建历史组合。固定存续名单和全期行情完整性要求仍使结果依赖事后资料，无法把名单生成解释为当时可执行的选池规则。参见 `config.yaml:2`、`config.yaml:5`、`strategy.py:129`、`strategy.py:139`、`strategy.py:300`、`strategy.py:337`、`README.md:49`。[BIL 发行与上市资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**通过。** 成交日先以 `(当日开盘价 + 当日分配) / 前收盘价` 更新上期持仓名义金额。开盘估值后的原持仓与现金决定资金总额，二分法求扣费后可配置金额，再用滞后目标权重算目标名义金额。成交名义金额来自目标和开盘持仓的差额，折算碎股份额时分母为当日开盘价。现金和目标残余在同一步确定。成交日收盘价只在随后乘入日内回报，未参与当日成交笔数、名义金额、份额或残余计算。参见 `strategy.py:155`、`strategy.py:223`、`strategy.py:231`、`strategy.py:237`、`strategy.py:254`、`strategy.py:259`、`strategy.py:260`。

## 参数敏感性

官方设定为 252 个交易日窗口、入选权重 5%–50%、窗口等权平均日收益下限、月首开盘调仓、一个交易日滞后、单边 3 bps 成本及 5 bps 滑点。求解每次最多 0.90 秒，未成功求解就中止。资产池与这些设定一同约束结果。正式日志记录六组，含一组官方配置和五组仅在 IS 运行的单因素变化（`config.yaml:10`、`config.yaml:16`、`config.yaml:21`、`strategy.py:164`、`strategy.py:179`、`strategy.py:350`、`strategy.py:355`）。以下指标取自该日志并四舍五入，本次审查未运行额外探测或重新选参。

- **窗口。** IS 基准配置的 CAGR 为 5.05%，Sharpe 为 0.805，年化双边换手约 4.57 倍。210 日时分别约为 5.51%、0.872 和 4.94 倍，294 日时约为 4.87%、0.773 和 4.03 倍。三个窗口的最大回撤均约为 −10.63%。窗口变化对收益和换手的影响更明显。
- **最小入选权重。** 4% 和 6% 时，IS CAGR 分别约为 5.19% 和 5.12%，Sharpe 约为 0.829 和 0.815，最大回撤约为 −9.90% 和 −10.60%。这两点只覆盖官方最小权重附近，半连续权重约束仍可能使持仓构成发生离散变化。
- **成本。** 成本和滑点翻倍至合计 16 bps 后，IS CAGR 降至约 4.67%，Sharpe 降至 0.747，最大回撤约为 −10.75%。较高换手使净表现对执行费用有实质敏感性。
- **压力与范围。** 官方 OOS 最大回撤约为 −24.93%，Sharpe 约为 0.650，较 IS 的 −10.63% 和 0.805 恶化。同期 SPY 最大回撤约为 −33.72%，Sharpe 约为 0.903。最差单日目标可能被少数极端情景主导，也未直接限制连续多日亏损。日志未覆盖最大权重、收益门槛、交易频率、资产池或参数交互引起的变化。现有结果支持描述局部 IS 敏感性，无法据此外推样本外稳健性。

## 建议

- 保存历史可得的 ETF 候选名单及纳入、退出和清算规则，并用交易所日历识别整日数据遗漏。把当前指标作为固定 ETF 池下的研究记录。
- 后续复审可按公告时间核对公司行动，并把应收分配与支付后可用资金分开。保留只改动成交日收盘价及之后价格的可复核测试，断言当日在开盘确定的名义金额、份额和剩余现金均保持一致。
- 统一策略标识和运行记录的路径说明。保留官方配置及本次已回测日志作为比较基线。

# REVIEW（Codex 自审）— 613_million_a_general_multi_objective_framew

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本次审查会话未编写该策略副本。
- 审查时间：2026-11-27 18:38:43 CET（Europe/Oslo）
- 结论：PASS
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/613_million_a_general_multi_objective_framew_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排器于 2026-11-27 18:28:19 CET（Europe/Oslo）启动，退出码 0，耗时 24 秒，状态为已回测。官方日志路径为 `/workspace/codex_runs/quant_burn/review_runs/613_million_a_general_multi_objective_framew_self/codex_rerun_logs/rerun_20261127_182847.log`，复算的 SHA-256 为 `44790a2be324a6b7c419a1bbbd0b308b9cee9edf26b00c37461e1d71f91afb7e`，与 `backtest_results.md:8` 一致。结果文件内嵌日志与复跑日志逐字一致。本会话复用这份官方日志，未再次运行策略。`backtest_results.md:5–7` 记录的是原目录命令与日志路径，审查副本内的 `logs/run_20261127_182819.log` 与复跑日志字节一致。

## 数字核对

`backtest_results.md:15–32` 与 `codex_rerun_logs/rerun_20261127_182847.log:1–18` 全部逐字一致。另逐项比对了策略与 SPY 的分期指标和 `RESULTS_JSON`。样本内 512 笔、样本外 320 笔，合计 832 笔，与结果文件第 9 行相符。代码在资产发生实际模拟买卖金额变动时计数，并要求两期均有成交（`strategy.py:239–252`、`strategy.py:345–348`）。样本外策略的年化波动率低于 SPY，最大回撤幅度也更小。其 CAGR、夏普和以 BIL 为代理的超额夏普均低于 SPY（日志第 12、15 行）。

```text
PARAM_COMBOS_TRIED: 6
RISK_TARGET_BELOW_MINIMUM: 43/192 rebalances
IS: {"cagr": 0.09622416609292772, "ann_vol": 0.13280894693557313, "sharpe": 0.7584824368689392, "sharpe_excess": 0.7401203395549696, "max_drawdown": -0.18989349542803247, "total_return": 1.282764041292105, "turnover": 7.760593152649997, "n_trades": 512}
OOS: {"cagr": 0.10898137593895951, "ann_vol": 0.15819766126305623, "sharpe": 0.7333491477645678, "sharpe_excess": 0.5733910101033342, "max_drawdown": -0.287439508009561, "total_return": 1.0594757651908862, "turnover": 3.573131015172438, "n_trades": 320}
FULL: {"cagr": 0.10178570367310624, "ann_vol": 0.1444454323171386, "sharpe": 0.7436492265713692, "sharpe_excess": 0.6575762214483363, "max_drawdown": -0.2874395080095611, "total_return": 3.7012972206903196, "turnover": 5.929098778405339, "n_trades": 832}
BENCHMARK SPY IS: {"cagr": 0.11519545533518705, "ann_vol": 0.14912969109289204, "sharpe": 0.8059736255516451, "sharpe_excess": 0.7894857603534825, "max_drawdown": -0.19351847234803576, "total_return": 1.6632216655285865, "turnover": 0.11121844573810917, "n_trades": 1}
BENCHMARK SPY OOS: {"cagr": 0.172239690913077, "ann_vol": 0.19775918282342783, "sharpe": 0.902957595356777, "sharpe_excess": 0.7749890788098706, "max_drawdown": -0.33722737548691095, "total_return": 2.0340271018741847, "turnover": 0.0, "n_trades": 0}
BENCHMARK SPY FULL: {"cagr": 0.13979546591500536, "ann_vol": 0.17208489214701153, "sharpe": 0.8468249281064849, "sharpe_excess": 0.7745365814843979, "max_drawdown": -0.33722737548691073, "total_return": 7.080286711512196, "turnover": 0.06257419511706738, "n_trades": 1}
```

## 主要问题

1. **中｜开盘成交与分配再投资偏理想化。** 模拟允许按观察到的日线开盘价定量并用该价成交，以恒定摩擦代替随流动性变化的成本。除息分配在开盘立即转成原 ETF 的持仓价值，省略了到账和再投资的时间差。XLF 的 2016 年事件实际为向原持有人派发 XLRE 份额，发行方列示的除权日与派发日不同。缓存当日的分红及资本利得均为零，代码沿用供应商归一化价格，没有单列应收 XLRE、到账或处置现金流。这是现金与收益时点的模型限制（`strategy.py:34–38`、`strategy.py:129–137`、`strategy.py:231–270`、`README.md:25–27`、`data_cache/yahoo_daily_v1_2743245d4f9bfcba.csv:2347`）。[基金披露](https://www.sec.gov/Archives/edgar/data/1064641/000119312516719418/R2.htm) · [发行方 Form 8937](https://www.ssga.com/library-content/products/fund-docs/etfs/us/tax-documents/US-Form-8937-XLF-Signed-New.pdf)
2. **中｜固定资产池限制结论的外推。** 配置锁定最早一批九只行业 ETF，后发基金始终不加入。模型也没有停牌、退市、清盘或退市收益处理。报告的表现对应这批基金及其实际历史行业分类变化（`config.yaml:2`、`strategy.py:71–81`、`strategy.py:310–338`、`README.md:27`）。
3. **低｜完整交易日缺失可通过数据校验。** 校验检查日期排序、区间端点与现有行的报价，却未对照交易所日历。如果供应商漏掉所有标的的同一个交易日，月初调仓可能顺延，回看窗口也会按剩余行计数。分配列缺值填零还可能掩盖漏报的分配。这两项是代码可见的风险，尚无证据表明触发于官方样本（`strategy.py:71–81`、`strategy.py:100–109`、`strategy.py:202–207`）。
4. **低｜审查文件名与本次交付不一致。** 结果文件预告 `REVIEW_codex_self.md`，本次交付为 `REVIEW_OUT.md`（`backtest_results.md:4`）。

## 数据与滞后

- 策略唯一的数据下载入口是 `yfinance.download`，使用 Yahoo Finance 免费公开日线及分配记录。标的限于九只行业 ETF、SPY 和 BIL。缓存记录的下载时间与日志首行一致。执行路径未接入 CRSP、WRDS、PERMNO、付费接口、加密货币数据源或券商下单接口。README 中 Crypto10 仅用于介绍论文（`strategy.py:28`、`strategy.py:84–109`、`strategy.py:310–344`、`config.yaml:2–4`、`README.md:9`）。[yfinance 数据来源说明](https://github.com/ranaroussi/yfinance/blob/main/doc/source/index.rst)
- 成本和滑点披露与实现一致。每一侧成交名义金额计手续费 3 bp 和滑点 5 bp，卖出时从卖款扣除，买入时计入支出。SPY 建仓承担相同摩擦。换手率以买卖金额之和除以当日调仓前开盘净值，再按期年化。BIL 日总收益只用于超额夏普，闲置现金收益为零（`config.yaml:19–20`、`strategy.py:54–56`、`strategy.py:231–252`、`strategy.py:279–298`、`strategy.py:332–346`、`README.md:23–25`）。
- 官方交易序列始于 2010-01-04，样本内截至 2018-12-31，样本外从 2019-01-02 到 2025-12-31。净值连续，切点沿用已有仓位。样本内按月用已到期标签重拟合，样本外冻结样本内末日的岭回归与标准化器，仍用每次信号日及此前的数据更新特征和协方差。代码将敏感性对照限制在样本内，正式输出始终取配置中的默认组合。配置与日志只说明本次运行的取参方式，无法证明默认参数在何时选定（`strategy.py:158–168`、`strategy.py:202–228`、`strategy.py:302–307`、`strategy.py:324–357`、官方日志第 18 行）。
- README 将本实现描述为论文思路的月频 ETF 改写，与代码吻合。论文联合训练深度预测、排序及组合目标，并在模型组合与最小方差端点之间做风险插值。此处以截面动量和波动率做岭回归，按预测排序求带权重上限的端点，再做方差插值。作者仓库提供的构建路径确实先按标的用全数据均值和标准差标准化，再切分样本。本实现的标准化只拟合于当期训练窗口（`README.md:7–17`、`strategy.py:140–199`）。[PVLDB 论文](https://www.vldb.org/pvldb/vol18/p466-zheng.pdf) · [作者数据处理代码](https://github.com/LIWEIDENG0830/MILLION/blob/main/dataset.py#L87-L127)

## 第二遍：滞后与幸存者偏差

- **信号、标签和报价。** 单独沿数据、训练、目标权重、成交的调用顺序复查。月初开盘记为 `f`，特征和协方差最晚取 `f−1` 的已结束日线。对训练行 `i`，标签终点是 `i + lag_sessions + forecast_sessions` 的开盘。拟合窗口的排他右边界为 `cutoff − lag_sessions − forecast_sessions + 1`，所以最后可用标签至多到拟合截点当日开盘。缺失开收盘价会报错，不向前或向后填充报价。全期预计算的标签经此窗口截断后进入训练。未发现同收盘成交或未来标签进入拟合（`strategy.py:71–81`、`strategy.py:129–168`、`strategy.py:202–225`、`strategy.py:262–270`、`config.yaml:18`）。
- **发布时间。** 信号依赖已结束的日线，无财报或宏观发布时间需要对齐。分配按除息日生效，无公告时间或历史版本字段。Yahoo 事后更正和特别分配的历史可得性无法由这份快照完全追溯。普通分配视为开盘再投资属于估值和资金时点假设。当前代码未见用成交日收盘反推开盘调整因子（`strategy.py:96–107`、`strategy.py:129–155`、`strategy.py:332–345`、`README.md:26`、`README.md:31–33`）。
- **基金名单与指数成分。** 配置中的九只 ETF 都已出现在回测前的基金监管披露中，所以交易开始时即可确定这份固定名单。XLRE、XLC 在样本开始后推出，始终被排除，也未拼接其成立前的收益。代码只读取 ETF 历史价格和分配，没有用今天的指数成员回填个股。由于程序要求每个行情日期都具备配置内各基金的报价，且没有退市规则，结果仍受固定存续名单和行业重分类限制，不能外推为逐日按当时可用基金组成的资产池（`config.yaml:2–9`、`strategy.py:71–81`、`strategy.py:202–207`、`strategy.py:310–338`）。[基金早期 SEC 披露](https://www.sec.gov/Archives/edgar/data/1064641/000095013504002995/b50474stnvcsr.txt) · [XLRE 成立信息](https://www.ssga.com/us/en/intermediary/etfs/state-street-real-estate-select-sector-spdr-etf-xlre) · [XLC 成立信息](https://www.ssga.com/us/en/intermediary/etfs/state-street-communication-services-select-sector-spdr-etf-xlc)

## 成交数量检查

**PASS。** 上日收盘持仓价值先乘以 `(当日开盘价 + 当日分配) / 上日收盘价`，得到开盘持仓价值。`rebalance` 用该向量、已有现金和已滞后的目标权重，求扣除摩擦后的可投资金额，再用“目标权重 × 可投资金额 − 已有开盘持仓价值”确定买卖名义金额。买入上限由已有现金与开盘净卖款决定。若将名义金额换为分数份额，分母是当日开盘价。当日收盘只在成交完成后通过日内价格比率更新持仓价值和净值，不会回算该日的成交额、持仓份额或剩余买入金额（`strategy.py:129–134`、`strategy.py:231–252`、`strategy.py:262–275`）。

## 参数敏感性

主参数为 60 日动量和波动率窗口、504 个已到期标签日期的训练窗、21 日预测期、126 日协方差窗、岭惩罚 10、单只 ETF 权重上限 35%、目标年化波动率 14%、滞后 1 个交易日、月初开盘调仓，以及单边 3 bp 手续费和 5 bp 滑点（`config.yaml:10–26`、`strategy.py:202–226`）。以下数值取自官方日志第 3–8 行，按显示精度四舍五入。未新增参数试验，也未改选默认参数。

| 样本内设定 | CAGR | 年化波动率 | 夏普 | 年化双边换手倍数 |
| --- | ---: | ---: | ---: | ---: |
| 默认 | 9.62% | 13.28% | 0.758 | 7.76 |
| 50 日特征窗 | 9.84% | 13.25% | 0.775 | 8.03 |
| 70 日特征窗 | 9.26% | 13.07% | 0.743 | 6.78 |
| 12% 波动率目标 | 9.51% | 12.71% | 0.778 | 6.54 |
| 16% 波动率目标 | 9.24% | 13.87% | 0.707 | 8.54 |
| 手续费及滑点各 10 bp | 8.61% | 13.29% | 0.688 | 7.76 |

特征窗的小幅扰动下，样本内夏普和 CAGR 变动较小。波动率目标对换手和夏普的影响更大，增加成本后 CAGR 和夏普均下降。全期风险诊断中有 43/192 次调仓的目标低于约束下的最低估计波动率，代码在这些月份回落到最小方差端点（`strategy.py:171–199`、日志第 10 行），因此 14% 是调仓时的目标，实际波动率可以更高。单项对照无法覆盖岭惩罚、训练窗、预测期、协方差窗、权重上限或延迟的敏感性。标签区间重叠且资产池窄，当前结果对这些参数及其联动的稳健性仍缺少证据（`strategy.py:150–168`、`config.yaml:11–26`）。

## 建议

1. 保留现有默认参数及官方日志哈希。把结果索引中的审查文件名对齐到 `REVIEW_OUT.md`，同时标明编排器复跑路径与原始结果记录路径。
2. 后续维护优先用交易所日历校验行情覆盖，记录分配的公告、除息和到账日期。把特别实物分配记为应收资产，并在实际可处置时入账。若扩展资产池，先明确基金上线、停牌、清盘及退市生效规则。
3. 如需进一步判断收益是否来自预测排序，先在样本内用同一资产池、调仓时点和成本比较等权与纯最小方差，预先固定规则后再使用新的留出期。

# REVIEW（Codex 自审）— 775_semiparametric_dynamic_copula_models_for

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写此策略副本。
- 审查时间：2026-11-27 19:53:25 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器提供的正式复跑。命令 `cd /workspace/codex_runs/quant_burn/review_runs/775_semiparametric_dynamic_copula_models_for_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。2026-11-27 19:49:03 CET（Europe/Oslo）开始，耗时 50 秒，退出码 0。日志 `/workspace/codex_runs/quant_burn/review_runs/775_semiparametric_dynamic_copula_models_for_self/codex_rerun_logs/rerun_20261127_195026.log`，实测 SHA-256 `6b7acd0b8235a7c531735d6ad88e94a42cf130adf3df2e7a6811292aa2626347`，与 `backtest_results.md:8` 一致。本会话未再次运行回测。

## 数字核对

`backtest_results.md:15–32` 的日志正文与复跑日志逐字节一致，包括全部样本内对照、策略与等权基准的分期指标、首笔信号与成交、参数组数和 `RESULTS_JSON`。逐项解析后，分期摘要与最终 JSON 对应字段一致。`backtest_results.md:9` 所列 266 笔由样本内 212 笔和样本外 54 笔组成。`backtest_results.md:5–7` 记录原目录的运行路径和日志路径，编排器提供的是审查副本路径。启动时间、耗时、退出码和日志哈希一致。

该策略确实在回测中调仓。程序更新份额、现金并扣除摩擦，只统计变动名义金额超过阈值的标的。主策略要求样本内外均有成交。见 `strategy.py:245–285`、`strategy.py:384–390`。以下为日志第 3–16 行原文。

```text
ROBUSTNESS (IS only)
  lookback_225: {"cagr": 0.08032962917237385, "ann_vol": 0.18774577797284073, "sharpe": 0.5060910433322967, "sharpe_excess": 0.3798295865633232, "max_drawdown": -0.35650877187613894, "total_return": 0.5776429703604573, "turnover": 15.883529449451807, "n_trades": 209}
  lookback_275: {"cagr": 0.07992858281124415, "ann_vol": 0.18600772225526857, "sharpe": 0.5070636777073367, "sharpe_excess": 0.37962294731417073, "max_drawdown": -0.35695653662050886, "total_return": 0.5741902420799112, "turnover": 13.220113282087311, "n_trades": 209}
  sample_covariance: {"cagr": 0.06451336172405608, "ann_vol": 0.1875036294541246, "sharpe": 0.42786051828362204, "sharpe_excess": 0.30143079392060157, "max_drawdown": -0.35811530673155334, "total_return": 0.44614932471358015, "turnover": 13.529437404900658, "n_trades": 201}
  friction_2x: {"cagr": 0.07845249424441159, "ann_vol": 0.18771168469439703, "sharpe": 0.4968845976805382, "sharpe_excess": 0.3705906270658375, "max_drawdown": -0.35604535892344047, "total_return": 0.5615361615946981, "turnover": 13.679381767489868, "n_trades": 212}
IS strategy: {"cagr": 0.08095646316727456, "ann_vol": 0.18773192276699055, "sharpe": 0.5092071765534133, "sharpe_excess": 0.38292879907070787, "max_drawdown": -0.35592292816751436, "total_return": 0.5830521687119885, "turnover": 13.681395540702244, "n_trades": 212}
IS equal-weight benchmark: {"cagr": 0.07177684514586535, "ann_vol": 0.18604429437429687, "sharpe": 0.4662994578170696, "sharpe_excess": 0.338861861486984, "max_drawdown": -0.3489666268286016, "total_return": 0.5053575904352376, "turnover": 2.7525417267987295, "n_trades": 213}
OOS strategy: {"cagr": 0.1376125619607924, "ann_vol": 0.11679913958400331, "sharpe": 1.162310761016622, "sharpe_excess": 0.8355101121086344, "max_drawdown": -0.10611295427541623, "total_return": 0.21336529391902892, "turnover": 2.534606066521264, "n_trades": 54}
OOS equal-weight benchmark: {"cagr": 0.12987739290114164, "ann_vol": 0.11694466867943272, "sharpe": 1.1026468249584367, "sharpe_excess": 0.776421241975256, "max_drawdown": -0.09902827475707121, "total_return": 0.20101098244135018, "turnover": 0.3962442045500251, "n_trades": 54}
FULL strategy: {"cagr": 0.09220690597573578, "ann_vol": 0.17566013480605228, "sharpe": 0.5905415448491458, "sharpe_excess": 0.4390359250962669, "max_drawdown": -0.35592292816751436, "total_return": 0.9208205599783736, "turnover": 16.21600160722351, "n_trades": 266}
FULL equal-weight benchmark: {"cagr": 0.08330619415389884, "ann_vol": 0.17424291615800297, "sharpe": 0.5469648083782427, "sharpe_excess": 0.3942224274553825, "max_drawdown": -0.3489666268286016, "total_return": 0.8079509986141693, "turnover": 3.1487859313487547, "n_trades": 267}
FIRST_SIGNAL: 2019-05-31 close
FIRST_FILL: 2019-06-03 open
PARAM_COMBOS_TRIED: 5
```

## 主要问题

1. **中｜固定存续篮子。** SPY、INDA、EWH 是事后选定并贯穿全段的固定标的，README 已披露。样本外仍沿用同一篮子。报告结果适用于这三只基金，无法据此估计包含关闭基金的可选池表现。见 `config.yaml:2`、`strategy.py:324–329`、`README.md:30–31`。
2. **中｜开盘成交和再投资近似。** 策略以同一开盘价估算并模拟成交碎股份额，双边成交额计入每边 5 bp 成本与 5 bp 滑点。基准同口径。模型未模拟开盘价差和冲击的时变性、部分成交或从观察开盘价到成交的延迟。除息日开盘再投资也会把分配现金当作当时即可使用，现金实际于付款日到账。见 `config.yaml:10–11`、`strategy.py:115–121`、`strategy.py:245–267`、`strategy.py:339–343`、`strategy.py:392–394`、`README.md:27–29`。 [State Street 的分配日期说明](https://www.ssga.com/us/en/intermediary/resources/documents/etf-dividend-distributions)
3. **低｜行情整行缺失会静默改变时序。** 校验能拦截已有行中的无效或缺失开收盘价，但不与交易所日历核对。若所有标的在同一交易日的数据整行缺失，收益会跨过该日，且月末信号或次日开盘可能被排到其他日期。下载时 `Capital Gains` 的缺值统一置零，无法区分无分配与漏报。README 中的缺失价格说明只覆盖保留在面板中的无效值。见 `strategy.py:51–63`、`strategy.py:98–101`、`strategy.py:209–232`、`README.md:26`。

**论文与 README。** 实现保留经验 Beta Copula、模拟协方差和含 EWO 的只做多最小方差配置。README 已披露改用三只美国上市 ETF、对称 Student-t 边缘、较少的模拟情景及月度调仓。论文使用三个单市场股票池、SGT 边缘和每日或每五日更新，绩效口径使用向前平移窗口的估计矩。本回测用调仓后的逐日组合净值计量。模型、主要成交规则和样本划分与 README 描述相符。见 `README.md:5–15`、`README.md:26–37`、`strategy.py:124–206`、`strategy.py:227–239`、`strategy.py:270–286`。 [论文第 2–5 节](https://arxiv.org/pdf/2504.12266)

## 数据与滞后

- 策略输入仅为 `yfinance` 提供的免费公开 Yahoo Finance 日线与公司行动，正式复跑使用 CSV 缓存，缓存抓取时间与日志首行一致。配置仅请求 SPY、INDA、EWH 和 BIL。程序未调用收费数据接口、CRSP、WRDS、PERMNO、加密货币数据源或经纪商 API，未包含实盘送单代码。BIL 的日收益只进入超额夏普。见 `config.yaml:2–3`、`strategy.py:28–33`、`strategy.py:66–101`、`strategy.py:289–305`、`strategy.py:324–353`。 [yfinance 数据来源](https://github.com/ranaroussi/yfinance/blob/main/README.md#download-market-data-from-yahoo-finances-api)
- 信号使用已收盘的美国上市 ETF 行情，无财报、宏观发布或海外本地收盘价的时点拼接。`auto_adjust=False` 读取 Yahoo 按拆股调整的开收盘价。代码按除息日用开盘价和当日分配额向前构造总收益因子，未将未来分配回填到信号日。公告、除息和付款时点独立，缓存只保存抓取时间，未保存每日发布或修订时间。见 `strategy.py:72–96`、`strategy.py:115–121`、`strategy.py:227–239`、`README.md:28–29`。 [yfinance 价格调整说明](https://ranaroussi.github.io/yfinance/advanced/price_adjustment.html) · [iShares 的公告、除息和付款日程](https://www.ishares.com/us/literature/shareholder-letters/isharesandblackrocketfsdistributionschedule.pdf)
- 样本内为 2019-06-03 至 2025-04-30，样本外为 2025-05-01 至 2026-10-30。四组对照在切分后的样本内面板拟合和模拟。官方组合跨边界连续计算，样本外逐期只使用当时已结束的滚动窗口。代码中未见用样本外成绩选择配置的路径。日志和代码能证明此次运行的分割方式，无法确定配置和篮子最早何时确定。见 `config.yaml:4–7`、`strategy.py:314–320`、`strategy.py:354–388`、`README.md:30`。

## 第二遍：滞后与幸存者偏差

- **信号到成交。** 单独重读了加载、日期映射、权重、成交和估值路径。月末由相邻行情日期跨月识别，`lag=1` 映射到后一条交易日记录。每个窗口只读到信号日收盘，均值与协方差均来自该窗口，无未来收益标签或全样本拟合。未发现同日收盘信号按同日收盘成交，也未发现开收盘价前向填充、反向填充或插值。日期映射依赖行情面板完整性。见 `config.yaml:8–9`、`strategy.py:51–63`、`strategy.py:209–239`、`strategy.py:270–285`、`strategy.py:333–335`。
- **发布与公司行动。** 除息因子只累乘至该日，收盘后可用的日线才进入信号。缓存中三只策略 ETF 在配置对应的开盘成交日均无非零分配或拆股记录，样本缓存也无拆股事件。抓取版行情仍可能包含事后修订，无法逐日重建当时可见的版本。见 `strategy.py:72–101`、`strategy.py:115–121`、`strategy.py:348–353`、`README.md:28–29`。
- **标的池。** 三只配置 ETF 均在预热期前上市，缓存覆盖所需区间，未见成立前回填。程序无基金退市清算、替代或逐期资格筛选，无法从当时的资料复现这份事后篮子的筛选过程。策略直接用基金历史成交价，没有读取现今指数成分并倒套历史。见 `config.yaml:2–4`、`strategy.py:51–63`、`strategy.py:324–329`、`strategy.py:348–353`、`README.md:31`。 [SPY 发行方资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [INDA 发行方资料](https://www.ishares.com/us/literature/fact-sheet/inda-ishares-msci-india-etf-fact-sheet-en-us.pdf) · [EWH 发行方资料](https://www.ishares.com/us/literature/fact-sheet/ewh-ishares-msci-hong-kong-etf-fund-fact-sheet-en-us.pdf)

## 成交数量检查

**PASS。** `strategy.py:245–247` 用成交日开盘价乘旧仓份额，再加现金，得到可用资金。`strategy.py:251–267` 以该开盘估值、滞后权重和摩擦率求出目标名义金额、买卖金额及剩余现金，最终以同一开盘价除出目标份额。`strategy.py:118–121` 的开盘换算因子只用截至当日开盘的行情和除息记录。`strategy.py:270–285` 先完成数量计算和成交，再用当日收盘价记净值。收盘净值只进入收益计算，未回传给成交函数。目标份额、买卖金额和现金余量均未使用成交日收盘价或更晚价格。

## 参数敏感性

- 主要设定为 250 个交易日窗口、8,192 组情景、Student-t 自由度 3–60、随机种子 775、月度更新、1 个交易日成交滞后、单边 5 bp 成本与 5 bp 滑点，以及只做多、目标满仓及 EWO 条件，未设置低于 100% 的单标的权重上限。EWO 使用同窗样本均值。见 `config.yaml:8–20`、`strategy.py:124–206`、`strategy.py:227–239`。
- 复用日志的样本内结果。默认年化收益约 8.10%，超额夏普约 0.383。225 日和 275 日窗口分别约为 8.03%／0.380、7.99%／0.380，局部收益与超额夏普变化小，累计换手分别约 15.88、13.22，默认约 13.68。双倍摩擦降至 7.85%／0.371。改用样本协方差降至 6.45%／0.301，低于同池等权的 7.18%／0.339，说明排序对协方差估计方法更敏感。见复跑日志第 4–9 行。
- 日志没有覆盖随机种子、情景数、边缘设定、EWO 或资产池的敏感性。经验联合尾部依赖有限窗口，均值噪声可能改变 EWO 可行域和头寸集中度。样本外只报告固定设定与等权，策略最大回撤较深。日志不支持将局部窗口稳定性外推至其他时期或资产池。未启动额外探测或用样本外比较选择参数。见 `strategy.py:148–206`、`strategy.py:356–397`、复跑日志第 10–11 行。

## 建议

1. 保留原样本外结果及固定篮子限制。若扩展结论，先冻结可按历史时点执行的纳入、最低存续期及退市处理规则，再使用后续独立期间评估。
2. 用交易所日历核对缺失整行，并区分公司行动的缺失与零分配。若提高成交测算精度，按付款日释放可用现金，单独检验观察开盘价后的成交延迟及开盘滑点。

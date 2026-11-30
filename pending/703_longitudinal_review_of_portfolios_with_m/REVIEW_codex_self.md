# REVIEW（Codex 自审）— 703_longitudinal_review_of_portfolios_with_m

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-27 19:18:24 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器记录的命令为 `cd /workspace/codex_runs/quant_burn/review_runs/703_longitudinal_review_of_portfolios_with_m_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。2026-11-27 19:16:03 CET 开始，耗时 4 秒，退出码 0，已回测。
  - 日志：`/workspace/codex_runs/quant_burn/review_runs/703_longitudinal_review_of_portfolios_with_m_self/codex_rerun_logs/rerun_20261127_191634.log`
  - SHA-256：`a02f24d14217e8670a692b988c6a6a489fac239211e50663398c21d67c550f59`。本会话复用该既有日志，重新计算的哈希与编排器记录及 `backtest_results.md:8` 一致。本会话未执行策略。报告的命令和日志路径指向原运行位置，副本日志亦保留原路径的警告行。报告内嵌日志正文与副本日志逐字一致。

## 数字核对

`backtest_results.md:15–33` 与日志第 1–19 行逐字一致，包括各样本、等权基准、样本内敏感性和 `RESULTS_JSON`。策略在样本内、样本外分别有 103、109 笔模拟买卖，合计 212 笔，与 `backtest_results.md:9` 一致。计数单位是单标的超过金额阈值的一侧买卖。`strategy.py:169–176`、`strategy.py:238–239`、`strategy.py:296–302`。

```text
IS: {"cagr": -0.012905106143834666, "ann_vol": 0.22773770924777362, "sharpe": 0.056848777821472844, "sharpe_excess": 0.01814030245986907, "max_drawdown": -0.47792393949413037, "total_return": -0.06278485639446918, "turnover": 1.4126539430929455, "n_trades": 103}
BENCHMARK_EQUAL_WEIGHT_IS: {"cagr": 0.052854101986701485, "ann_vol": 0.2706543868536452, "sharpe": 0.3253352548001087, "sharpe_excess": 0.29277851368893004, "max_drawdown": -0.5515734216182131, "total_return": 0.29319328906699016, "turnover": 0.5798128565724673, "n_trades": 180}
OOS: {"cagr": 0.040027190749829744, "ann_vol": 0.28684797872665285, "sharpe": 0.2825058764430857, "sharpe_excess": 0.19128906179547925, "max_drawdown": -0.605110919972287, "total_return": 0.26472939282900376, "turnover": 0.8542223101178474, "n_trades": 109}
BENCHMARK_EQUAL_WEIGHT_OOS: {"cagr": 0.0680846265404853, "ann_vol": 0.33688999327689756, "sharpe": 0.3669049184454139, "sharpe_excess": 0.28921018725585274, "max_drawdown": -0.6504603193848942, "total_return": 0.4831324136211348, "turnover": 0.32961813378802324, "n_trades": 216}
FULL: {"cagr": 0.01561009002504421, "ann_vol": 0.2615884612273148, "sharpe": 0.19140181082251906, "sharpe_excess": 0.12155152934017295, "max_drawdown": -0.6278870050482421, "total_return": 0.18532353952237535, "turnover": 1.1082017006755747, "n_trades": 212}
BENCHMARK_EQUAL_WEIGHT_FULL: {"cagr": 0.061130530661291926, "ann_vol": 0.3084818033747357, "sharpe": 0.34827568153914584, "sharpe_excess": 0.28902201307776726, "max_drawdown": -0.6504603193848946, "total_return": 0.9179768840925766, "turnover": 0.44340879223445523, "n_trades": 396}
PARAM_COMBOS_TRIED: 7
```

## 主要问题

1. **中｜固定资产池有幸存者和覆盖偏差。** 三个标的由配置直接指定，缺少样本起点可复核的纳入规则、当时的候选名录及退市处理。历史上已有这三种暴露，仍只能将结果解释为所选篮子的表现。等权基准共享该篮子和同一偏差。`config.yaml:2`、`strategy.py:52–59`、`strategy.py:288–302`、`README.md:34`。
2. **中｜开盘成交与成本模型依赖流动性假设。** 模拟同时取得各标的开盘价，以分数份额按该价全部成交。费用和滑点合计按买卖金额收取 20 基点，滑点以现金扣减建模。开盘价差、容量、部分成交和停牌未显式建模，存托费用和分红税费也未单列。实现与披露的固定基点及分数份额口径一致。`config.yaml:12–13`、`strategy.py:159–176`、`strategy.py:193`、`README.md:27–28`、`README.md:33–35`。
3. **中｜样本外是历史切分。** 变体输入截到 2019-12-31，默认参数从配置读取，未见按样本外指标选参的执行路径。默认持仓连续进入 2020–2025 年，协方差随当时行情滚动。该研究参考 2025 年发表的论文，现有材料无法证明设计及参数在样本外起点已冻结。`config.yaml:6–17`、`strategy.py:208–216`、`strategy.py:273–291`、`README.md:26`。
4. **低｜行情校验未核对完整交易日历和成交量。** 数据索引须升序且无重复，每个已存在行的所需价格须为正且有限，首尾覆盖允许七天误差。如果某个交易日从所有序列同时缺失，当前校验可能通过，月初信号或开盘成交可能被顺延。正价也无法确认开盘有实际流动性。`README.md:36` 记载的截断、扰动及成交量自检没有对应的日志行，本会话通过静态路径审查定量，未复跑作者自检。`strategy.py:33–49`、`strategy.py:57–59`、`strategy.py:185–216`。
5. **低｜缓存读取出现兼容性警告。** 日志第 1–2 行提示 `float_precision` 已弃用。本次退出码为 0，结果正文完整。`strategy.py:67–69`、`backtest_results.md:6`、`backtest_results.md:15–16`。

## 数据与滞后

行情输入只有 Yahoo Finance 经 yfinance 免费公开接口取得的日线及其本地缓存。缓存覆盖配置中的预热和回测区间，时间戳与日志一致。COLO、CIB、EC 使用开收盘价，ILF 仅提供分组所用的收盘收益，BIL 仅用于事后计算超额夏普。未发现 CRSP、WRDS、PERMNO、付费接口、加密货币行情、券商接口或订单提交代码。`config.yaml:2–8`、`strategy.py:22–26`、`strategy.py:52–98`、`strategy.py:182–184`、`strategy.py:221–235`、`strategy.py:273–277`。[yfinance 数据接口说明](https://ranaroussi.github.io/yfinance/)

论文用 2024 年 1 月 17 日的成交量快照选出四只本地股票，按重叠历史区间估计均值与协方差，并用 ICOLCAP 和 TES 2024 做 CAPM 及组合比较。代码把它改编为美元计价篮子的月度滚动配置，对 ILF 划分的两组协方差最小化最大组合方差。论文的事后成交量排名、CAPM 预期收益和整段权重未进入策略。改编内容与 README 披露相符。`README.md:7–14`、`README.md:25–26`、`strategy.py:101–156`、`strategy.py:208–216`。[原论文第 2–3 节](https://arxiv.org/pdf/2507.15111)

月内首个行情交易日收盘后形成信号，下一行情交易日开盘模拟成交。日线的可得时点按当日收盘后处理，无财报、宏观发布或其他发布滞后因子。缓存只保留事后下载时间，无法核对逐日原始发布时间或供应商修订历史。`config.yaml:11`、`strategy.py:64–72`、`strategy.py:77–95`、`strategy.py:197–216`、`strategy.py:265–266`。

## 第二遍：滞后与幸存者偏差

- **滞后与标签。** 单独沿读取、信号、排队、成交路径复读。收益使用 `pct_change(fill_method=None)`，缺价会报错，执行路径无前填、后填或未来收益标签。ILF 分位数与压力标签仅由截至信号日的窗口计算，即使较早的窗口内观察使用了窗口末日才确定的阈值，计算结果也只在该窗口末日收盘后用于决策。买卖按队列中的滞后目标在开盘处理，随后才用当日收盘价记账。同日 BIL 收益仅进入统计。未发现同收盘成交、跨窗口标签泄漏或忽略已使用因子的发布日期。`strategy.py:33–49`、`strategy.py:101–110`、`strategy.py:182–216`、`strategy.py:221–235`、`strategy.py:265–277`。
- **资产身份与历史成分。** 基金资料显示 COLO 对应的 GXG 在样本前已成立，样本内的代码变更为同一基金延续，基金跟踪的指数曾变更。CIB 的旧 ADS 因重组退出上市，由同代码新 ADS 一比一承接。EC 当时已在纽约上市，ILF 与 BIL 亦在预热前成立。按基金本身的历史行情建模，未用今日指数成分重建历史持仓。当前代码依赖 Yahoo 的连续映射，无历史标识生效表，也无终止上市的退出路径。固定篮子可以按当时证券身份定义，但缺少证据表明具体名单依当时信息确定，幸存者偏差仍然存在。`config.yaml:2–5`、`strategy.py:33–59`、`strategy.py:179–184`、`README.md:33–34`。[基金成立与历史代码](https://assets.globalxetfs.com/funds/documents/colo/Fact-Sheet_COLO.pdf) · [GXG 更名公告](https://www.sec.gov/Archives/edgar/data/1432353/000143235325000338/ck0001432353-20250523.htm) · [CIB 发行人公告](https://www.sec.gov/Archives/edgar/data/2058897/000119312525121701/d915929d8k12b.htm) · [EC 历史年报](https://www.sec.gov/Archives/edgar/data/1444406/000114420414024992/v375286_20f.htm) · [ILF 基金资料](https://www.ishares.com/us/products/239761/ishares-latin-america-40-etf) · [BIL 基金资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**通过。** 成交入口只把待执行权重、旧持仓和现金、当日开盘价及费率传给 `fill_at_open`。旧份额乘以开盘价得到原持仓市值，与现金相加得到开盘净值。以开盘净值求解扣费后的可投入比例，由目标金额除以同一开盘价得到新份额，新旧持仓差额决定成交数量及名义金额。当日收盘价在此之后用于估值，期末净值未回传给定量函数。后续公司行动如对截至成交时点的价格作统一比例回溯调整，同标的调整份额反向重标，现金成交额与权重不变。按本规则允许的成交日开盘口径，未发现使用成交日收盘或后续价格反推经济持仓。`strategy.py:77–89`、`strategy.py:159–176`、`strategy.py:190–216`、`README.md:27`、`README.md:33`。

## 参数敏感性

主参数为 252 个交易日回看、ILF 收益第 25 百分位压力阈值、月度调仓、滞后 1 个交易日、5 基点费用与 15 基点滑点，以及固定资产池和多头全额配置约束。以下数字来自既有日志的样本内结果并作四舍五入，未另做探测或按样本外结果选值。`config.yaml:2–17`、`strategy.py:130–141`、`strategy.py:208–216`、`strategy.py:243–254`、`codex_rerun_logs/rerun_20261127_191634.log:5–13`。

- **回看窗口。** 默认样本内 CAGR 为 −1.29%，超额夏普为 0.0181。改为 210／294 日后，CAGR 为 −1.68%／−2.40%，超额夏普为 −0.0007／−0.0313。年化波动变化较小，超额夏普符号对窗口长度敏感。
- **压力阈值。** 第 20／30 百分位对应的 CAGR 为 −1.24%／−0.85%，超额夏普为 0.0216／0.0384，成交计数为 78／105。阈值变化下收益和成交笔数均有变动，压力样本仍是窗口中的一小部分。
- **成本与模型。** 费用和滑点翻倍时，CAGR 降至 −1.57%，超额夏普降至 0.0058。合并为单一协方差时，CAGR 为 −2.09%，超额夏普为 −0.0179，年化双边换手从 1.413 降至 0.727。分组法在样本内增加换手，超额夏普优势有限。
- **适用范围。** 所列变体的样本内 CAGR 均为负，默认规格的全样本波动低于等权，CAGR 与夏普也低于等权。变体只逐项改变一个设定，调仓频率、滞后、资产池和参数交互缺乏敏感性证据。`codex_rerun_logs/rerun_20261127_191634.log:6–17`。

## 建议

- 入库时保留固定篮子、历史样本外切分和费用假设的披露。若扩展为选券研究，记录当时的候选名录、纳入标准、证券标识生效日和退市或换券处理。
- 复核成交假设时，保留成交日开盘定量，并用独立交易日历和开盘报价或成交量补充行情检查。归档开盘定量的扰动测试记录。
- 新规格如需比较，先确定规则与成本假设，再用预留数据评估。现有日志只支持对列出的样本内变体作比较。

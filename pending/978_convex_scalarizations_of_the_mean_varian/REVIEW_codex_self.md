# REVIEW（Codex 自审）— 978_convex_scalarizations_of_the_mean_varian

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写这份策略副本。
- 审查时间：2026-11-28 16:46:33 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器在字节副本上执行 `cd /workspace/codex_runs/quant_burn/review_runs/978_convex_scalarizations_of_the_mean_varian_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，2026-11-28 16:24:01 CET（Europe/Oslo）开始，退出码 0，外部耗时 5 秒，脚本内 `ELAPSED_SECONDS: 2.59`。
- 官方复跑日志：`/workspace/codex_runs/quant_burn/review_runs/978_convex_scalarizations_of_the_mean_varian_self/codex_rerun_logs/rerun_20261128_162437.log`。实际计算的 SHA-256 为 `160f0c977d5df6630800740d863049498df665ffb262260d6fe14a192c491bd6`，与 `backtest_results.md:8` 一致。本会话复用该官方日志，未另行复跑。结果文件第 5、7 行记录原目录命令及日志路径，审查副本中的对应日志字节一致。

## 数字核对

`backtest_results.md:15–35` 与官方复跑日志整个正文逐字一致。日志中的正式分段指标、全样本指标和全样本等权基准与 `RESULTS_JSON` 逐字段相符。正式策略在 IS 有 335 笔模拟成交，OOS 有 396 笔，合计 731 笔，与 `backtest_results.md:9` 一致。程序按非零买卖额统计各 ETF 的模拟成交，并要求两个区间均有成交（`strategy.py:229–241,284–285,341–346`）。

```text
OFFICIAL IS {"cagr": 0.07435882496767943, "ann_vol": 0.049296682072946005, "sharpe": 1.4797970833528011, "sharpe_excess": 1.4669384455271417, "max_drawdown": -0.05904839111118754, "total_return": 0.7734707039791993, "turnover": 1.3633496067078947, "n_trades": 335}
BENCHMARK EQUAL_WEIGHT IS {"cagr": 0.07022947368631982, "ann_vol": 0.0793764810692944, "sharpe": 0.8948786271329381, "sharpe_excess": 0.8872644371731667, "max_drawdown": -0.11824318746337203, "total_return": 0.7197461315846561, "turnover": 0.438399221231816, "n_trades": 672}
OFFICIAL OOS {"cagr": 0.048007813136220934, "ann_vol": 0.07049057522609041, "sharpe": 0.7004985412104497, "sharpe_excess": 0.3560894898131529, "max_drawdown": -0.16132002838276482, "total_return": 0.45382490869308323, "turnover": 1.3256894094014402, "n_trades": 396}
BENCHMARK EQUAL_WEIGHT OOS {"cagr": 0.09393575600652682, "ann_vol": 0.10330823659295241, "sharpe": 0.9209266354908644, "sharpe_excess": 0.6856422302884954, "max_drawdown": -0.1910440271714582, "total_return": 1.0472029322856455, "turnover": 0.3305049830820623, "n_trades": 672}
OFFICIAL FULL {"cagr": 0.06110807158039022, "ann_vol": 0.06081564493403182, "sharpe": 1.005821335767428, "sharpe_excess": 0.8017094354761564, "max_drawdown": -0.16132002838276538, "total_return": 1.5783158842823748, "turnover": 1.3445288669506184, "n_trades": 731}
BENCHMARK EQUAL_WEIGHT FULL {"cagr": 0.08201180211046322, "ann_vol": 0.09210857267461603, "sharpe": 0.9019770729235899, "sharpe_excess": 0.7669744238807653, "max_drawdown": -0.19104402717145985, "total_return": 2.520669323366997, "turnover": 0.38447891484037594, "n_trades": 1344}
```

## 主要问题

1. **中｜固定基金池存在幸存者及选择偏差。** 组合使用七只事后选定、覆盖整个回测区间的基金，整段报价缺失检查会直接中止。未记录基于历史时点的入选、替换或清算规则。等权基准沿用同一基金池，比较仍受基金池选择约束（`config.yaml:2–7`，`strategy.py:147–159,300–309,347–349`，`README.md:38–39`）。
2. **中｜开盘成交和分配到账是近似。** 买卖均按开盘名义金额扣 2 bps 费用和 3 bps 滑点，代码将两项合计并在买卖预算中直接扣减。模型假设开盘可按比例成交、份额可分、卖出款当场可用于买入。成本披露与实现一致，开盘深度和规模相关冲击未建模。分配现金统一在除息后 21 个交易日释放，可能早于或晚于实际付款，影响再投资时点（`config.yaml:13–15`，`strategy.py:222–241,244–263,317–319`，`README.md:21–22,41`）。
3. **低｜交易日完整性检查有缺口。** 代码验证首尾覆盖、日期唯一及现有行的价格有效性，调仓日和滞后以快照行序计算。如果数据源漏掉所有标的的同一交易日，就可能改变月末或次月首日落位。此次快照的已有行均通过报价检查，无证据表明该缺口影响本次指标（`strategy.py:141–159,198–213`）。
4. **低｜文档措辞和运行标识。** `README.md:14` 的“参数按月用历史数据重新估计”应明确为每月估计收益矩并重新求目标权重，正式四矩系数固定（`strategy.py:163–176,211–218,317–342`）。`config.yaml:1` 的策略标识在 `978_` 后多一个空格，并原样进入 `RESULTS_JSON`（`strategy.py:362–373`）。`backtest_results.md:4` 所列自审文件名与本次交付的 `REVIEW_OUT.md` 不同。

论文第 2–4 节的四矩标量化、样本方差分母和 Lemma 6(ii) 凸性条件与代码一致。默认系数落在论文第 4.3 节的网格上。代码用联合收益情景、解析梯度和 SLSQP 在多头单纯形求解，检查一阶最优性间隙。README 已披露从论文的静态股票实验改为滚动基金配置，以及 FISTA、全网格、稀疏剪枝和杠杆做空的实现差异。相关开源项目仅出现在参考资料中（`README.md:5–15,43`，`strategy.py:9–14,55–66,163–195`）。[Steenkamp 原文](https://arxiv.org/html/2302.10573) · [highOrderPortfolios 源码](https://github.com/dppalomar/highOrderPortfolios/blob/master/R/MVSK.R) · [Riskfolio-Lib 教程 57](https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/Tutorial%2057%20-%20Mean%20Variance%20Skewness%20Kurtosis%20Optimization.ipynb)

## 数据与滞后

- 当前配置仅使用 Yahoo Finance 免费公开日线及分配，缓存未命中时经 yfinance 匿名访问 Yahoo 图表端点。副本缓存的下载时间与日志相符，列名与配置相符。无 CRSP、WRDS、PERMNO、加密货币数据抓取或付费接口。执行路径仅在内存中模拟成交，无券商接口及下单代码（`config.yaml:2–3`，`strategy.py:76–135,222–266,298–310`）。
- 信号由历史收盘价、前收盘价和当期除息分配算出，执行使用 Yahoo 的拆股调整、未作分配调整的开收盘。BIL 的日总收益只用于超额夏普。日线无额外宏观或财报发布时间依赖，分配金额假定在除息日收盘已知。快照只有下载时间，无法逐日确认实际公告时点与事后修订（`strategy.py:110–114,130–159,269–281,303–310`，`README.md:22,42`）。
- 日志所载正式 IS 为 2010-01-04 至 2017-12-29，OOS 为 2018-01-02 至 2025-12-31。先连续模拟全程再按日期分段，OOS 继承 IS 持仓和现金状态，按当时可用历史滚动估计。四组敏感性只读取 IS 截止前的数据，代码沿用配置中的正式系数，未按 OOS 分数选择。回顾性分段无法确认参数与基金池在 2018 年前已锁定。OOS 的 CAGR 和超额夏普低于等权基准，波动与最大回撤幅度也较低（`strategy.py:289–295,308–349`，`README.md:20,27,39`，复跑日志第 10–11、21 行）。

## 第二遍：滞后与幸存者偏差

- 单独沿数据准备、月度目标、开盘执行再读一遍。月末信号窗口止于信号日收盘，成交索引严格晚于信号索引，当前配置滞后一个交易日。使用当日开盘执行，执行完成后才用当日收盘估值。收益的 `shift(1)` 取前收盘，优化窗口没有未来收益标签。缺价报错，未发现报价向前填充、回填或插值。报价和分配来自事后下载的快照，仍有补录和修订风险，代码未逐项核对分配公告时点及实际付款日（`config.yaml:8–10`，`strategy.py:130–159,198–218,251–264,306–310`）。
- 据发行方资料，所纳入的七只基金及参照 BIL 均在预热起点前已成立或上市，副本快照首尾及期间已有行均有开收盘价。未见成立前补行情或期内退市后续价。代码直接使用基金价格，不调用事后指数成分名单。存续至样本末在历史时点不可预知，固定基金池缺少当时可执行的选池和退市处理依据，故幸存者偏差仍成立（`config.yaml:2–7`，`strategy.py:94–118,141–159,300–310`，`README.md:38`）。[SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [QQQ](https://www.invesco.com/us/en/financial-products/etfs/invesco-qqq-trust-series-1.html) · [EFA](https://www.ishares.com/us/products/239623/ishares-msci-eafe-etf) · [IEF、TLT](https://www.ishares.com/us/literature/brochure/ishares-product-list-en-us.pdf) · [GLD](https://www.spdrgoldshares.com/usa/gld/) · [DBC](https://www.invesco.com/us/en/financial-products/etfs.html) · [BIL](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 成交日 `i` 先用 `opens[i] / closes[i-1]` 把旧仓位从前收盘市值换算到开盘市值。预算求解以该开盘市值及可用现金为基础，在滞后目标权重和双边成本下算出每只基金的买卖名义额，隐含份额变动为净成交额除以该开盘价。当天新计提的分配留在应收队列，未进入本次成交预算。成交完成后才使用 `closes[i] / opens[i]` 做收盘估值。成交份额、名义额和剩余仓位均未使用成交日收盘价或更晚价格（`strategy.py:222–241,251–264`）。

## 参数敏感性

- 主要参数是 500 个交易日滚动窗口、收益尺度 100（百分点）、四矩系数 `[0.75, 0.125, 0.05, 0.075]`、月度调仓滞后 1 个交易日、分配现金滞后 21 个交易日、费用 2 bps 和滑点 3 bps。固定基金池及多头全仓约束也会影响结果（`config.yaml:2,8–18`，`strategy.py:163–185`）。
- 官方日志第 4–8、18 行记录一组正式规格和四项 IS 对照。偏度系数取 0.025 和 0.075 时，IS 超额夏普约为 1.460 和 1.472，正式值约 1.467。费用及滑点均翻倍后约为 1.453。删除偏度和四阶项后，IS CAGR 约由 7.44% 升至 8.10%，超额夏普约由 1.467 降至 1.370，年化换手约由 1.36 倍升至 2.40 倍。所测偏度区间及翻倍摩擦的影响有限，去掉高阶项明显改变回报、风险与换手的取舍（`strategy.py:321–339`）。
- 测试未分别扰动回看长度、四阶项系数、收益尺度、调仓时点、到账滞后或基金池。缩放收益时，各阶矩按不同幂次变化，固定系数下各项的相对重要性随之改变。三、四阶矩也容易受极端收益支配。现有日志仅支持上述局部 IS 判断。此次审查未另做敏感性探针、调参或改变正式规格。

## 建议

- 将结果描述为固定基金池的历史研究。后续若要评估基金选择偏差，先冻结历史时点入选、成立后最短历史和退市处理规则，再保留公开交易日历、分配公告及付款日记录和数据快照哈希。
- 后续敏感性优先在 IS 预先指定回看期、收益尺度及第四中心矩权重的少量对照，保留现有 OOS 结果。修正文档中“按月估计参数”的表述及策略标识和审查文件名。

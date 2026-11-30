# REVIEW（Codex 自审）— 700_novel_risk_measures_for_portfolio_optimi

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话只做审查，策略由另一会话编写。
- 审查时间：2026-11-27 19:18 CET（Europe/Oslo）
- 结论：待修
- 复跑：复用编排器的官方运行。命令 `cd /workspace/codex_runs/quant_burn/review_runs/700_novel_risk_measures_for_portfolio_optimi_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，开始于 2026-11-27 19:14:48 CET（Europe/Oslo），耗时 4 秒，退出码 0。日志 `/workspace/codex_runs/quant_burn/review_runs/700_novel_risk_measures_for_portfolio_optimi_self/codex_rerun_logs/rerun_20261127_191453.log`。实算 SHA-256 为 `3e261c4660f37f8ea52d31be78a73a9ea107596b4cdb1d63ebf8172cb88fbbf8`，与 `backtest_results.md:8` 一致。本会话未再次运行全样本回测。

## 数字核对

`backtest_results.md:15–34` 的完整日志块与官方日志逐字节相同，包括样本内敏感性、各期指标和 `RESULTS_JSON`。`backtest_results.md:9` 的全样本 `n_trades` 与日志一致。文档第 5–7 行所列工作目录及日志位置与本次引用的副本路径不同，审查副本内的 `logs/run_20261127_191448.log` 与官方复跑日志逐字节相同。

```text
EXECUTION: first signal 2008-12-31 close | first fill 2009-01-02 open | lag 1 session(s) | cost 2 bps and slippage 3 bps per side
IS | CAGR 5.06% | annual volatility 6.09% | Sharpe 0.842 | excess Sharpe 0.839 | max drawdown -12.39% | total return 48.38% | annual turnover 317.95% | fills 772
OOS | CAGR 5.25% | annual volatility 7.83% | Sharpe 0.694 | excess Sharpe 0.409 | max drawdown -19.59% | total return 58.43% | annual turnover 366.56% | fills 895
FULL | CAGR 5.16% | annual volatility 7.06% | Sharpe 0.749 | excess Sharpe 0.581 | max drawdown -19.59% | total return 135.09% | annual turnover 343.67% | fills 1667
BENCHMARK IS monthly equal weight | CAGR 11.56% | annual volatility 14.16% | Sharpe 0.844 | excess Sharpe 0.842 | max drawdown -23.70% | total return 139.75% | annual turnover 45.78% | fills 1440
BENCHMARK OOS monthly equal weight | CAGR 10.25% | annual volatility 13.55% | Sharpe 0.790 | excess Sharpe 0.625 | max drawdown -28.56% | total return 140.52% | annual turnover 32.82% | fills 1620
BENCHMARK FULL monthly equal weight | CAGR 10.86% | annual volatility 13.84% | Sharpe 0.816 | excess Sharpe 0.730 | max drawdown -28.56% | total return 476.65% | annual turnover 38.92% | fills 3060
PARAM_COMBOS_TRIED: 6
```

策略产生实际改变头寸和现金的模拟买卖。成交计数来自非零买卖额，代码要求各报告区间和基准至少有一笔成交（`strategy.py:180–192,224–239,257–258,351–352`）。

## 主要问题

1. **高｜XLF 实物分配按拆分调整价隐含转为 XLF 敞口。** XLF 于 2016-09-19 除权，向持有人分配 XLRE 份额。Yahoo 在 `events.splits` 报告该事件，缓存中的前期 XLF 报价已调整，且除权日现金股息和资本利得字段均为零。策略保留固定的拆分调整份额，以 XLF 报价连续估值，从未入账 XLRE 份额、应收权益或处置所得，也未计入相应处置摩擦。这使持有 XLF 的账本把原应单列为 XLRE 份额的价值继续暴露于 XLF，偏离 `README.md:23–24,30` 所述的持仓与分配规则。等权基准确定跨越事件持有 XLF，XLF 收益还进入策略的滚动聚类输入。对策略实际持仓及各指标的影响方向和幅度未重算。此项是待修原因（`strategy.py:29–31,69–79,209–220,224–238,294–303,335–337`，`data_cache/history_ad9398996bc082cc.csv:2346–2347`）。[基金向 SEC 提交的公告](https://www.sec.gov/Archives/edgar/data/1064641/000119312516719418/R2.htm) · [发行人分配记录](https://www.ssga.com/library-content/products/fund-docs/etfs/us/tax-documents/US-Form-8937-XLF-Signed-New.pdf) · [Yahoo XLF 事件和报价](https://query1.finance.yahoo.com/v8/finance/chart/XLF?period1=1473897600&period2=1474588800&interval=1d&events=div%2Csplits%2CcapitalGains)
2. **中｜固定池存在幸存者和研究者选择偏差。** 配置没有预热起点当时留存的选池规则或成分档案。每只基金都须覆盖整段样本，缺列或缺数会使运行中止，缺少基金停牌、清算或退市后的持仓处置路径。`README.md:34` 已披露固定池偏差。同池等权对照也继承该限制（`config.yaml:2–8`，`strategy.py:34–45,270–278,294–303,335–337`）。
3. **低｜月末判断依赖行情日期。** 程序用下一条行情记录的月份判定月末，只拦截超过七个日历日的间隔。若数据源整行漏掉一个月末交易日，验证可放行，信号还会提前一个交易日。此项是数据校验缺口，本审查未认定官方运行发生了这种错位（`strategy.py:34–45,153–168,331–334`）。

论文式 (2) 的归一化解析权重与式 (3) 的相关系数方差目标均能在代码中对应。README 披露了仅做多、取消 C1 收益下限、用 ETF 和固定收缩强度、取消原文逐年调参等改动。公开示例的解析解和滚动窗口、skfolio 教程的时间切分和等权对照也与 README 的引用相符（`strategy.py:93–150,335–337`，`README.md:7–16`）。[论文第 2–4 节](https://arxiv.org/html/2508.03704v1) · [公开示例源码](https://github.com/akaraman29-lab/-equal-correlation-portfolio/blob/main/equal%20weight%20portfolio.py) · [skfolio 教程](https://skfolio.org/auto_examples/maximum_diversification/plot_1_maximum_diversification.html)

## 数据与滞后

- 唯一行情来源是免费公开的 Yahoo Finance 日线及分配数据，代码通过 yfinance 获取或读取本地缓存。缓存时间戳与日志相同。策略和基准只涉及配置中的 ETF，BIL 仅作超额夏普参考。代码无 CRSP、WRDS、PERMNO、付费接口、加密货币数据抓取、券商接口或订单发送路径（`config.yaml:2–3`，`strategy.py:20–26,55–79,270–278,294–307,328–368`）。[yfinance 数据来源说明](https://github.com/ranaroussi/yfinance#download-market-data-from-yahoo-finances-api)
- 普通现金分配在除息日计入信号收益，组合按前一收盘持仓确认应收，60 个日历日后才转为可用现金。该延迟是披露的模型假设，缓存没有逐笔公告、支付和数据修订时间戳。没有宏观或财报数据输入和相应的发布日期滞后。XLF 的实物分配属于上列账户处理缺口（`strategy.py:203–220,294–303`，`config.yaml:17`，`README.md:24,30,34`）。[SEC 投资者教育网站的除息说明](https://www.investor.gov/introduction-investing/investing-basics/glossary/ex-dividend-dates-when-are-you-entitled-stock-and)
- 费用和滑点均已披露并计入现金，每边合计 5 bp（费用 2 bp、滑点 3 bp），从卖出收入中扣减并加在买入支出上。模型允许零碎份额，假设开盘参考价可同时用于定量和撮合，开盘流动性和市场冲击未经单独建模（`config.yaml:13–17`，`strategy.py:172–192,201–202`，`README.md:23,34`）。
- 样本内为 2009-01-02 至 2016-12-30，样本外为 2017-01-03 至 2025-12-31。各变体只用截断后的样本内数据，正式结果始终走默认配置。完整模拟跨分界结转持仓、现金及应收款，代码逐值核对样本内前缀。样本外仍按过去窗口更新权重。前缀核对使用同一行情快照，无法检出数据源的事后修订（`config.yaml:4–8,18–23`，`strategy.py:294–334,339–349`）。

## 第二遍：滞后与幸存者偏差

- **信号到成交。** 单独重读月度目标、日收益和撮合调用链。默认 `fill_index - lag` 指向前一个交易日，窗口截至该日收盘。下一行只提供跨月日期，价格不进信号。簇标签和排名均来自同一历史窗口，无未来收益标签，`shift(1)` 只取上一行收盘。模拟拒绝信号日期等于或晚于成交日的目标，开盘成交后才按当日收盘估值。未发现同一收盘发信号并成交的路径（`config.yaml:14`，`strategy.py:93–106,153–168,224–239,294–302,331–334`）。
- **行情填充与发布滞后。** 重试仅用相同日期及标的字段补缺，有限值检查遇到剩余缺口就报错，无向前、向后填充或跨日价格替代。普通除息分配按当日已生效的事件处理，应收不得参与当天开盘定量。缓存是事后快照。普通拆分可通过统一份额单位处理，XLF 的实物分配则改变了持仓所含证券。月末有整行漏数时，日期判断仍有上列风险（`strategy.py:34–51,62–79,160–164,209–236,295–303`）。
- **资产池。** 配置中的所有标的在缓存预热首日和样本末日均有报价，未见使用上市前合成历史或把 ETF 退市后的报价续填。发行人也确认参考基金 BIL 在预热开始前已挂牌。代码交易的是 ETF 本身，无当今指数成分名单回填历史的路径。固定名单在当时可以列出，但没有同时点材料证明当时会选出这组基金。要求完整历史且缺少退市规则，保留幸存者偏差（`config.yaml:2–8`，`strategy.py:34–51,55–79,270–278,294–303`，`data_cache/history_ad9398996bc082cc.csv:2–5,4681`）。[BIL 发行人挂牌资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**结果为 PASS。** `opening_fill` 仅接收旧份额、当日开盘价、开盘可用现金、先前目标权重和摩擦率。先用开盘价估算旧持仓价值，解出扣减交易摩擦后的可投入金额，再从目标参考金额减去旧仓开盘市值，最后用当日开盘价将买卖后的金额换算为份额。应收分配只在换手率分母和组合估值中使用，成交日收盘及后续价格均不进入成交金额、目标剩余金额或份额计算。成交日收盘价在回写持仓后才参与净值计量（`strategy.py:172–192,209–239`）。

## 参数敏感性

主要设定是 252 个交易日窗口、8 簇、20% 协方差收缩、月末信号和 1 个交易日成交滞后、每边 2 bp 费用及 3 bp 滑点、分配转为可用现金的 60 个日历日延迟。固定 ETF 池、簇内第一名规则和长仓约束也会影响结果（`config.yaml:2,9–23`，`strategy.py:93–150,153–169`）。以下只采用官方日志第 4–9 行的样本内结果，未做额外探查或选择参数。

| 样本内设定 | 超额夏普 | 年化换手率 | 最大回撤 |
| --- | ---: | ---: | ---: |
| 默认 | 0.839 | 317.95% | -12.39% |
| 窗口 210 日 | 0.905 | 392.89% | -12.55% |
| 窗口 294 日 | 1.005 | 286.49% | -8.47% |
| 收缩 10% | 0.843 | 334.31% | -12.45% |
| 收缩 30% | 0.849 | 303.69% | -12.35% |
| 每边费用 10 bp、滑点 15 bp | 0.733 | 317.68% | -12.81% |

窗口变化对应明显的换手和回撤差异。两档收缩的风险调整收益与默认相近，换手仍有变化。费用压力下超额夏普从 0.839 降至 0.733，基准相同期间为 0.842。默认策略样本外波动和回撤低于等权基准，超额夏普也更低。簇数、资产池、调仓时点、滞后和付款延迟均未做变体检验。簇划分和簇内第一名是离散选择，排名接近时小幅改变窗口也可能更换头寸（`strategy.py:93–106,312–329`）。这些敏感性读数和基准比较都沿用现有的 XLF 记账口径。

## 建议

1. 在入库前用发行人公告对齐 XLF 除权日、分配生效与交付日，明确记入收到或应收的 XLRE 份额及任何处置。用同一现金和持仓规则复核策略、等权基准及事件前后的各期指标，避免同一分配既包含在价格调整里又单独入账。保留原参数以评估修正影响。
2. 用当时可知的交易所日历定义月末，核对每个应有交易日。保留按历史日期可重建的 ETF 候选池规则及退市或清算处理方式。若继续使用固定池，将结论限定在该指定篮子内。

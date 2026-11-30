# REVIEW（Codex 自审）— 835_breaking_the_dimensional_barrier_for_con

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写这份策略。
- 审查时间：2026-11-28 04:08:52 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器的官方运行。本会话未另启回测。命令 `cd /workspace/codex_runs/quant_burn/review_runs/835_breaking_the_dimensional_barrier_for_con_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-28 03:59:54 CET（Europe/Oslo），耗时 1 秒，退出码 0。日志 `/workspace/codex_runs/quant_burn/review_runs/835_breaking_the_dimensional_barrier_for_con_self/codex_rerun_logs/rerun_20261128_040008.log`，实算 SHA-256 为 `c3786f491d5cf6c225a577b48cc836f2b0e53e16c49ce4d798dd23524ae71664`，与 `backtest_results.md:8` 一致。该文件第 5–7 行登记的是原目录路径。同文件第 15–31 行与复跑日志逐字节相同。

## 数字核对

```text
ROBUSTNESS (IS ONLY)
barrier=0.001: {"cagr": 0.057968180985625395, "ann_vol": 0.09737947677114256, "sharpe": 0.6275440103089315, "sharpe_excess": 0.58497397318949, "max_drawdown": -0.1689954036594835, "total_return": 0.857408069573147, "turnover": 3.8479232879616574, "n_trades": 1452}
barrier=0.0015: {"cagr": 0.05795365489697102, "ann_vol": 0.09539227850606588, "sharpe": 0.6384621240748478, "sharpe_excess": 0.5949860970591238, "max_drawdown": -0.1699496728904426, "total_return": 0.857127864465054, "turnover": 3.6281163983145728, "n_trades": 1452}
barrier=0.003: {"cagr": 0.057106851313502904, "ann_vol": 0.09067132884472946, "sharpe": 0.6580201200645334, "sharpe_excess": 0.612234688802743, "max_drawdown": -0.17148077113825444, "total_return": 0.8408594605728994, "turnover": 3.110902248887112, "n_trades": 1452}
friction_multiplier=2.0: {"cagr": 0.05413585546614419, "ann_vol": 0.09365083507131912, "sharpe": 0.6099636499161591, "sharpe_excess": 0.5656910094777701, "max_drawdown": -0.1709374796958374, "total_return": 0.7848012623235507, "turnover": 3.4340360098876355, "n_trades": 1452}
IS STRATEGY 2010-01-04 to 2020-12-31: {"cagr": 0.057761223977217835, "ann_vol": 0.0936397623281448, "sharpe": 0.6466967433239547, "sharpe_excess": 0.6023906008095918, "max_drawdown": -0.17069762345084594, "total_return": 0.8534195379106375, "turnover": 3.4348172399050707, "n_trades": 1452}
IS BENCHMARK: {"cagr": 0.10541133075961451, "ann_vol": 0.09270627474832718, "sharpe": 1.1276829268653474, "sharpe_excess": 1.0822472195846946, "max_drawdown": -0.1880620913019364, "total_return": 2.007771841006459, "turnover": 0.3198621150924851, "n_trades": 264}
OOS STRATEGY 2021-01-04 to 2025-12-31: {"cagr": 0.11628288850007551, "ann_vol": 0.09920211782485075, "sharpe": 1.1587443816507246, "sharpe_excess": 0.8500946318065007, "max_drawdown": -0.11341055019734847, "total_return": 0.7295114252300188, "turnover": 2.961124475484921, "n_trades": 660}
OOS BENCHMARK: {"cagr": 0.07817618298172468, "ann_vol": 0.108447252602594, "sharpe": 0.7483077435519858, "sharpe_excess": 0.46587832870860996, "max_drawdown": -0.2116903203263082, "total_return": 0.45478918600311347, "turnover": 0.18367002111886155, "n_trades": 120}
FULL STRATEGY 2010-01-04 to 2025-12-31: {"cagr": 0.07567588680302495, "ann_vol": 0.0954101705184792, "sharpe": 0.8124989518192174, "sharpe_excess": 0.6825315320922454, "max_drawdown": -0.17069762345084594, "total_return": 2.2055102665609634, "turnover": 3.28708254324819, "n_trades": 2112}
FULL BENCHMARK: {"cagr": 0.09684424848001183, "ann_vol": 0.09787624715111554, "sharpe": 0.9935813552738767, "sharpe_excess": 0.8664260655672557, "max_drawdown": -0.21169032032630908, "total_return": 3.3756739482608777, "turnover": 0.2773866981101547, "n_trades": 384}
PARAM_COMBOS_TRIED: 5
```

`backtest_results.md:9` 的全样本成交笔数为 2112，等于样本内 1452 笔与样本外 660 笔之和。日志的分期策略摘要和全样本基准摘要与 `RESULTS_JSON` 对应指标一致。代码按模拟买卖金额扣费并更新持仓和现金，按资产统计非零成交（`strategy.py:205-222`、`strategy.py:225-250`、`strategy.py:253-271`）。策略的年化收益和夏普在样本内、全样本均低于基准，在所报告的样本外区间高于基准。全样本最大回撤绝对值小于基准。

## 主要问题

1. **中｜产品筛选与幸存者偏差。** 固定标的名单由历史样本结束后选定，全期有效报价又是运行前提。未纳入同期清盘或退出的备选基金，也缺少样本开始前冻结名单的记录。策略与基准比较只覆盖所列产品及这段历史（`config.yaml:9-11`、`strategy.py:96-104`、`strategy.py:279-294`、`README.md:51-52`）。
2. **中｜分配记录的时点精度。** 信号使用当前历史快照上的除息日金额，供应商缺少首次发布、修订与实际付款时刻。本次无法排除后来补录或更正改变历史信号。30 个交易日只模拟应收款转为可用现金的时间，可能提前或推迟资金可用日（`strategy.py:74-80`、`strategy.py:96-106`、`strategy.py:243-247`、`config.yaml:35`、`README.md:53`）。
3. **中｜开盘成交与成本简化。** 手续费和滑点分别披露为单边 5 基点。代码合计按买卖绝对金额扣费，基准沿用同一执行规则。模型假定各标的按开盘价同步足额成交，允许碎股和即时使用卖出款，实际价差、冲击及交收差异未纳入（`config.yaml:31-35`、`strategy.py:205-222`、`strategy.py:283-289`、`strategy.py:329-335`、`README.md:27`、`README.md:54`）。
4. **低｜入库元数据。** `config.yaml:1` 的策略标识在 `835_` 后多了一个空格，原样进入 `RESULTS_JSON`，按目录名匹配的消费者可能漏配。`backtest_results.md:4` 引用的审查文件名也与本次交付的 `REVIEW_OUT.md` 不一致（`strategy.py:337-339`、`strategy.py:358`）。

论文 v6 的方法是连续时间的消费与投资联合控制，P-PGDPO 使用神经网络生成策略、估计伴随量，并按状态求解带障碍项的哈密顿量。代码实现的是 ETF 历史联合情景上的单期 CRRA 效用优化与月度再平衡，沿用对数障碍的约束处理思路。README 对方法差异的说明与代码一致，正式回测也未检验论文的误差界或维度扩展结论（`strategy.py:110-171`、`strategy.py:181-202`、`README.md:7-13`、`README.md:57`）。[论文 v6 第 4–6 节](https://arxiv.org/html/2501.12600v6)

## 数据与滞后

- 唯一行情来源为 Yahoo Finance 免费公开的美国上市基金日线和公司行为。缓存命中时直接读 CSV，只有缺缓存时才经 yfinance 下载配置中的标的。数据读取和模拟路径未接入 CRSP、WRDS、PERMNO、加密资产、付费行情、券商 API 或实际下单（`strategy.py:37-80`、`strategy.py:96-107`、`strategy.py:205-250`、`config.yaml:9-11`）。[Yahoo Finance 历史数据说明](https://help.yahoo.com/kb/finance/historical-prices-adjusted-close-sln2311.html)、[yfinance 文档](https://ranaroussi.github.io/yfinance/)
- 信号使用拆股同口径的相邻收盘价和截至信号日的除息分配，包括存在时的资本利得分配。没有使用股息后复权的 `Adj Close`，也没有财报、宏观数据或其发布日期输入。开盘只可动用此前已到模拟入账日的款项，当日分配在成交后确认为应收（`strategy.py:51-55`、`strategy.py:93-106`、`strategy.py:230-247`、`README.md:28`）。
- 样本内为 2010-01-04 至 2020-12-31，样本外为 2021-01-04 至 2025-12-31。默认设定连续模拟后切分指标，样本外承接持仓并按同一参数滚动估计。敏感性计算截断在样本内，代码逐期比较加入样本外数据前后的样本内默认权重。该隔离说明代码的取数路径，无法确证研究设定在历史样本外开始前已经冻结（`config.yaml:3-7`、`strategy.py:295-326`、`strategy.py:341-349`、`README.md:52`）。

## 第二遍：滞后与幸存者偏差

- **时间顺序。** 单独重读调仓执行路径。月末最后一个交易日是信号日，默认在次月首个交易日开盘执行。日收益只取相邻收盘和当日分配。历史切片止于信号行，重叠情景也全部在该行或此前结束，无未来收益标签。缺失行情导致报错，未见前向填充或反向填充。成交在本日收盘估值前完成，未见同日收盘信号同日收盘成交。分配记录的首次发布及修订时点仍无法从快照核实（`config.yaml:32`、`strategy.py:84-106`、`strategy.py:174-202`、`strategy.py:225-247`、`strategy.py:283-289`）。
- **上市、退市与成分。** 本地行情快照中，配置内各标的从预热期首条记录到样本末日均有正的开盘与收盘报价，未见上市前或退市后填价。代码只读取基金本身的价格，未用事后指数成分名单重构个股持仓。固定池的成员在预热期已有报价，但回看全期仍有数据才接受整批输入，且没有加入、退市、清盘或替换规则。样本开始时可以手工指定这些基金，无法按当时信息重建这份事后名单的入选理由（`data_cache/yahoo_97473eb809964a9c.csv:1-5`、`config.yaml:3-11`、`strategy.py:84-104`、`strategy.py:279-294`、`README.md:52`）。[BIL 发行方资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)、[DBC 发行方资料](https://www.invesco.com/us/en/financial-products/etfs/invesco-db-commodity-index-tracking-fund.html)

## 成交数量检查

**通过。** 旧持仓先以「上日收盘市值 × 成交日开盘价 ÷ 上日收盘价」得到开盘市值（`strategy.py:230-235`）。随后用旧持仓开盘市值、可用现金、已滞后的目标权重和费率求解扣费后的目标持仓金额及其变动额。隐含成交股数是变动额除以当日开盘价，应收但尚未入账的分配也未进入资金预算（`strategy.py:205-222`、`strategy.py:236-240`）。在这一轮执行中，成交日收盘价只在再平衡后用于新仓位估值。数量、成交额及目标余额均未使用成交日收盘或更晚价格。基准调用同一模拟函数（`strategy.py:241-249`、`strategy.py:329-335`）。

## 参数敏感性

- 配置的主要参数包括月度调仓、252 个交易日回看窗、21 日重叠情景、126 日半衰期、CRRA 风险厌恶系数 2、障碍强度 0.002、单只风险资产上限 30% 及组别上限 60% / 65% / 40%。执行参数包括 1 个交易日滞后、单边 5 基点手续费加 5 基点滑点，以及 30 个交易日分配资金延迟（`config.yaml:13-39`、`strategy.py:174-200`）。
- 官方日志的三个样本内障碍变体（0.001、0.0015、0.003）年化收益约为 5.71%–5.80%，夏普约为 0.628–0.658，年化双边成交额约为组合价值的 3.11–3.85 倍。该范围内收益变化较小，风险与换手仍随障碍强度变化。费用翻倍时，样本内默认设定的年化收益约从 5.78% 降至 5.41%，超额夏普约从 0.602 降至 0.566（`codex_rerun_logs/rerun_20261128_040008.log:3-8`）。
- 现有测试只覆盖障碍强度和费率。重叠情景会重复使用相同交易日，回看窗、情景长度、半衰期、权重上限和固定基金池的结果仍可能敏感。官方结果不足以评估样本外参数稳健性。本次只使用官方日志和代码，未追加参数试验或依据样本外结果选参（`strategy.py:181-201`、`strategy.py:305-327`、`README.md:56`）。

## 建议

1. 保存回测起点可获得的基金名单与入选依据。若扩大适用范围，用逐期可得的上市、清盘及替换记录重建基金池。
2. 用带首次发布时间、付款日和拆股口径的历史公司行为记录，检查除息信号、应收款及可动用现金的时点。保留一项小型回放检查，扰动成交日收盘价后比较开盘成交额和隐含股数。
3. 在样本内预先限定少量回看窗、情景期限、半衰期和执行成本变体，并保留当前默认结果供比较。同步对齐策略标识与审查文件引用。

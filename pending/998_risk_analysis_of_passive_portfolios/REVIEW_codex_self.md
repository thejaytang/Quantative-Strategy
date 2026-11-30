# REVIEW（Codex 自审）— 998_risk_analysis_of_passive_portfolios

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写本策略副本。
- 审查时间：2026-11-29 00:07:33 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器在字节副本中运行 `cd /workspace/codex_runs/quant_burn/review_runs/998_risk_analysis_of_passive_portfolios_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-28 20:45:22 CET（Europe/Oslo），耗时 1 秒，退出码 0，已回测。
- 日志：`/workspace/codex_runs/quant_burn/review_runs/998_risk_analysis_of_passive_portfolios_self/codex_rerun_logs/rerun_20261128_204544.log`。实算 SHA-256 为 `0794a9208844200e292fc5a31f2b9a4c3ea1ff3059cb2e8cf76323d6f4cfac4f`，与 `backtest_results.md:8` 一致。本会话复用该官方日志。

## 数字核对

`backtest_results.md:15–33` 的 19 行正文与复跑日志逐字节一致，且与审查副本内的 `logs/run_20261128_204522.log` 相同。`backtest_results.md:5–7` 记的是原运行命令及路径，复跑路径见上。`RESULTS_JSON` 的分期指标与各行输出相同，IS 的 160 笔加 OOS 的 368 笔等于全样本的 528 笔，与 `backtest_results.md:9` 一致。代码实际更新模拟持股和现金，并按非零名义金额变动逐标的计数。首笔成交日期也与缓存中的开盘日序列相符。`strategy.py:119–140`，`strategy.py:176–195`，复跑日志第 11–19 行。

```text
PARAM_COMBOS_TRIED: 5
IS (USD): {"cagr": 0.44589557436825533, "ann_vol": 0.17529060971453816, "sharpe": 2.19251641240506, "sharpe_excess": 2.194782972079866, "max_drawdown": -0.09760107685880481, "total_return": 0.8326608260070107, "turnover": 1.240144519473242, "n_trades": 160}
OOS (USD): {"cagr": 0.03795865690047706, "ann_vol": 0.14854178442773197, "sharpe": 0.3250782896612929, "sharpe_excess": 0.051229368774232606, "max_drawdown": -0.19168431757785231, "total_return": 0.15096057397434892, "turnover": 0.44114163151397073, "n_trades": 368}
FULL (USD): {"cagr": 0.14773519773766242, "ann_vol": 0.15737222098621753, "sharpe": 0.9544726556685399, "sharpe_excess": 0.7749616126322701, "max_drawdown": -0.223586176568209, "total_return": 1.109320356201338, "turnover": 0.6834765733565629, "n_trades": 528}
BENCHMARK NIFTYBEES.NS IS (USD): {"cagr": 0.37493611754549505, "ann_vol": 0.15925308636540753, "sharpe": 2.080166038930344, "sharpe_excess": 2.083086374288022, "max_drawdown": -0.10934493526272948, "total_return": 0.6872460743383411, "turnover": 0.6076626257102037, "n_trades": 1}
BENCHMARK NIFTYBEES.NS OOS (USD): {"cagr": 0.07694005735494613, "ann_vol": 0.12823526549359007, "sharpe": 0.6422208626381462, "sharpe_excess": 0.32486518739140396, "max_drawdown": -0.18955869103209444, "total_return": 0.3227711265232063, "turnover": 0.0, "n_trades": 0}
BENCHMARK NIFTYBEES.NS FULL (USD): {"cagr": 0.1597612083346549, "ann_vol": 0.13850719034103204, "sharpe": 1.139660831215926, "sharpe_excess": 0.9356017718903115, "max_drawdown": -0.19983821689642534, "total_return": 1.2318403904743938, "turnover": 0.1843020710945233, "n_trades": 1}
RISK_JSON: {"pre_invasion": {"start": "2021-08-24", "end": "2022-02-23", "equal_weight_inr": {"ann_vol": 0.1519908830639166, "daily_var": 0.015825342867141656, "daily_es": 0.020779674020150716, "sessions": 127, "tail_sessions": 7}, "benchmark_inr": {"ann_vol": 0.14705685251924763, "daily_var": 0.01607529835034449, "daily_es": 0.021928969758305144, "sessions": 127, "tail_sessions": 7}, "equal_target_at_window_end": {"regularized_ann_vol": 0.16586061438122948, "market_beta": 0.9364360589937637, "residual_variance_share": 0.11501798660457964, "mctr": {"AXISBANK.NS": 0.15950691367478043, "DRREDDY.NS": 0.11787014524427644, "HDFCBANK.NS": 0.17111947772737038, "ICICIBANK.NS": 0.18394453649271117, "INFY.NS": 0.17854190715786114, "RELIANCE.NS": 0.1692897141927901, "TCS.NS": 0.13494367015909814, "WIPRO.NS": 0.21166855040094829}, "cctr": {"AXISBANK.NS": 0.019938364209347553, "DRREDDY.NS": 0.014733768155534555, "HDFCBANK.NS": 0.021389934715921297, "ICICIBANK.NS": 0.022993067061588896, "INFY.NS": 0.022317738394732643, "RELIANCE.NS": 0.021161214274098762, "TCS.NS": 0.016867958769887267, "WIPRO.NS": 0.026458568800118536}}}, "early_invasion": {"start": "2022-02-24", "end": "2022-08-23", "equal_weight_inr": {"ann_vol": 0.1991653655395975, "daily_var": 0.022104962969364705, "daily_es": 0.028627112919639246, "sessions": 122, "tail_sessions": 7}, "benchmark_inr": {"ann_vol": 0.17446239497884025, "daily_var": 0.020645575412306605, "daily_es": 0.024641499419725012, "sessions": 122, "tail_sessions": 7}, "equal_target_at_window_end": {"regularized_ann_vol": 0.15205717389775814, "market_beta": 1.0634627435165824, "residual_variance_share": 0.1474706615479037, "mctr": {"AXISBANK.NS": 0.1450076956056428, "DRREDDY.NS": 0.09180370556267928, "HDFCBANK.NS": 0.10960571757219705, "ICICIBANK.NS": 0.14197194164644103, "INFY.NS": 0.20571250207029235, "RELIANCE.NS": 0.11791285658195828, "TCS.NS": 0.18837944965690975, "WIPRO.NS": 0.21606352248594463}, "cctr": {"AXISBANK.NS": 0.01812596195070535, "DRREDDY.NS": 0.01147546319533491, "HDFCBANK.NS": 0.01370071469652463, "ICICIBANK.NS": 0.01774649270580513, "INFY.NS": 0.025714062758786543, "RELIANCE.NS": 0.014739107072744785, "TCS.NS": 0.02354743120711372, "WIPRO.NS": 0.027007940310743078}}}}
FIRST_FILL: 2020-07-02 | 已回测 | 待审查
RESULTS_JSON: {"strategy": "998_ risk_analysis_of_passive_portfolios", "data_range": {"start": "2020-07-01", "end": "2025-12-31"}, "is": {"cagr": 0.44589557436825533, "ann_vol": 0.17529060971453816, "sharpe": 2.19251641240506, "sharpe_excess": 2.194782972079866, "max_drawdown": -0.09760107685880481, "total_return": 0.8326608260070107, "turnover": 1.240144519473242, "n_trades": 160}, "oos": {"cagr": 0.03795865690047706, "ann_vol": 0.14854178442773197, "sharpe": 0.3250782896612929, "sharpe_excess": 0.051229368774232606, "max_drawdown": -0.19168431757785231, "total_return": 0.15096057397434892, "turnover": 0.44114163151397073, "n_trades": 368}, "full": {"cagr": 0.14773519773766242, "ann_vol": 0.15737222098621753, "sharpe": 0.9544726556685399, "sharpe_excess": 0.7749616126322701, "max_drawdown": -0.223586176568209, "total_return": 1.109320356201338, "turnover": 0.6834765733565629, "n_trades": 528}, "benchmark": {"cagr": 0.1597612083346549, "ann_vol": 0.13850719034103204, "sharpe": 1.139660831215926, "sharpe_excess": 0.9356017718903115, "max_drawdown": -0.19983821689642534, "total_return": 1.2318403904743938, "turnover": 0.1843020710945233, "n_trades": 1}}
```

## 主要问题

1. **严重度 高｜幸存者偏差限制结论。** 股票池由研究时选出的八只存续公司组成，银行和软件股集中。样本前有行情只能支持这些股票当时存在。材料缺少当时冻结的完整候选池、选股规则及退出记录。ETF 与等权篮子的成分也不同，风险差异无法单独归因于权重。`config.yaml:2–14`，`strategy.py:83–100,326,346–347`，`README.md:24,43`。
2. **严重度 中｜除息日提前获得购买力。** 代码在当日开盘调仓前将旧仓分派直接计入可用现金。缓存显示 2023-06-02 为月度成交日，且有 INFY.NS 分派。该金额和登记日先前已公布，但股东到 2023-06-28 才批准，实际于 2023-07-03 支付。模拟在批准和付款前使用了这笔现金，可改变同次调仓的成交金额；README 已披露提前入账假设。`strategy.py:102–105,182–190,119–126`，`data_cache/yahoo_daily_c861b0b869823c54.csv:965`，`README.md:27,46`。[Infosys 董事会公告](https://www.infosys.com/investors/documents/outcome-board-meeting-13apr2023.pdf)，[Infosys 批准及付款记录](https://www.infosys.com/investors/reports-filings/quarterly-results/2023-2024/q1/documents/q1-fy24-financial-results-auditorsreports.pdf)
3. **严重度 中｜日历和基准估值依赖行情覆盖。** 指数、ETF 和个股的开盘报价若同日全部缺失，该日会从日历消失，滞后断言仍只检查剩余日期。日志列明 2025-10-24 沿用基准前收，价格变动推迟到下一次有效收盘，影响收益时点。README 另披露 2020-11-14 特别交易时段的 ETF 异常报价及预热期拆分量纲异常。代码检查缺值和正值，保留其余供应商报价。`strategy.py:86–100,344–345`，`README.md:24,45`，复跑日志第 3 行。
4. **严重度 中｜研究结果与论文的比较口径不同。** 论文及作者 R 示例比较固定成分配权，Markowitz 权重在战前估计后冻结。此处为八股日线等权调仓、ETF 买入持有，最小方差只在 IS 滚动。README 披露了这些改动。日志的卢比压力窗口显示，等权的入侵前波动已高于 ETF，入侵后窗口的波动、VaR 与 ES 也均高于 ETF。每段 ES 仅用 7 个尾部观测，无法据此辨识战争的因果影响。`strategy.py:154–165,235–245,249–284,328–347`，`README.md:9–11,44,47`，复跑日志第 17 行。[论文第 4、6 节](https://arxiv.org/html/2407.08332v1)，[作者 R 示例](https://raw.githubusercontent.com/sourish-cmi/quant/main/Chap_Risk_Anal_of_Passive_Portfolio/README.md)

## 数据与滞后

- 唯一行情来源是 `yfinance` 获取的 Yahoo Finance 免费公开日线，入口仅读取本地 CSV 或在缓存缺失时调用 `yf.download`。配置和快照均是 NSE 股票、ETF、指数、美元兑卢比和美国国库券 ETF。代码未接入 CRSP、WRDS、PERMNO、加密货币数据、付费行情、券商或下单接口。`strategy.py:25–76,289–292,316–325`，`config.yaml:2–14`。[yfinance 数据来源说明](https://github.com/ranaroussi/yfinance#readme)
- 每期首个交易日收盘排定目标，默认下一交易日开盘成交。股票开盘缺值报错。每侧成本 12 bp、滑点 5 bp，买卖双边按各自名义金额扣除。分数股、固定开盘成交价以及省略冲击、容量、税费细目和实际交收的假设均有披露。`config.yaml:19–23`，`strategy.py:119–140,182–209,325`，`README.md:26–28,46`。
- IS 为 2020-07-01 至 2022-02-23，OOS 为 2022-02-24 至 2025-12-31，沿用分界前现金和仓位。参数对照止于 IS 末日，正式规格直接取配置，连续路径的 IS 切片与截断路径逐日相等。事件边界为事后留出，代码断言只能核对运行路径，名单和默认参数的历史冻结日期缺少同期记录。`config.yaml:15–31`，`strategy.py:168–171,328–360`，`README.md:25,32,36,43–44`。

## 第二遍：滞后与幸存者偏差

- 单独重读执行链。等权仅依赖日历，最小方差只读取截至信号日收盘的尾随收益。信号处理在当日成交及估值之后，正滞后及成交日期差均有检查。战争标签只在事后计量和风险报告出现。基准缺收盘的前填仅向过去取值，用于估值与诊断。汇率和 BIL 截至严格前一日期，沿用更早的报价时没有最长陈旧期，且两者只进入美元计量。程序不使用财报或宏观数据。企业行动的公告、批准与支付时间，以及供应商历史修订，均缺少逐时点记录。股息购买力有上文的实例。`strategy.py:95–105,111–116,168–209,249–264,306–308,321–324,342–362`。
- 固定名单无历史指数成分输入或重建逻辑，未用今日成分回填指数。NIFTYBEES 与 BIL 成立均早于数据起点，缓存覆盖到样本末，未见成立前回填或样本内退市承接。策略要求名单有连续报价，遇缺失即报错，缺少停牌、退市、换股或清算规则。README 的样本前资料和报价可支持标的当时存在，但缺少可按当时信息复做的完整入选规则。`config.yaml:2–18`，`strategy.py:55–59,83–100,186–190,292,326,346–347`，`README.md:24,43`。[NIFTYBEES 发行方资料](https://mf.nipponindiaim.com/FundsAndPerformance/Pages/NipponIndia-ETF-Nifty-50-BeES.aspx)，[BIL 发行方资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**价格时点规则 PASS。** 成交日开盘价先给既有份额估值，再加账面现金，求出预留双边摩擦后的可分配金额。该金额乘滞后的目标权重得到目标名义金额，减去开盘旧仓名义金额得到买卖金额，再以同一开盘价折算目标份额。成交日收盘价直到成交结束后才读入净值计算。ETF 建仓使用同一函数。提前计入股息会影响资金预算，数量公式仍只用开盘价。`strategy.py:119–140,182–209,346–347`。

## 参数敏感性

主规格是八股等权、每月调仓、滞后一交易日、每侧 17 bp。风险窗口 63 日、收缩先验常数 0.01、尾部概率 5% 是诊断或最小方差对照参数，默认等权不依赖这些估计。年化按 252 日，样本边界和股票池也影响比较。`config.yaml:2–31`，`strategy.py:143–151,198–209,216–245,328–340`。

- 官方日志共列 5 组 IS 规格。按月、每两个月、每三个月等权的美元 CAGR 约为 44.59%、43.03%、43.82%，年化波动都约为 17.5%。每侧摩擦翻倍至 34 bp 后，月度等权 CAGR 约为 44.29%。这些变体的 IS 表现接近，成交频率和换手仍有差异。复跑日志第 4–10 行。
- 月度最小方差把 IS 年化波动从约 17.53% 降至 17.09%，年化双边换手从约 1.24 升至 4.12，CAGR 降至 38.38%。改变配权的影响大于这些频率和费率变体。日志未扰动股票池、信号滞后、风险窗口、收缩先验或样本边界，无法判断这些设置附近的稳定性。复跑日志第 5–10 行。
- 固定规格的 OOS 美元 CAGR 约为 3.80%，同期 ETF 约为 7.69%，且策略年化波动高于 ETF。IS 的相对优势未延续到这段历史留出期。本会话未新增敏感性试跑或据 OOS 调参。复跑日志第 11–16 行。

## 建议

1. 保存形成期候选名单、入选依据、冻结日期和证券退出记录。用同一股票池构造市值权重对照，识别配权本身的影响。
2. 除息日将符合条件的分派记为应收，到账后才计入开盘购买力。对照交易所交易日历和原始行情核对缺值、特别时段与异常拆分，再更新受影响指标。
3. 若继续评估，先冻结开盘执行假设、股票池、摩擦和比较窗口，在 IS 内检验相邻参数，保留未参与选择的历史留出期。

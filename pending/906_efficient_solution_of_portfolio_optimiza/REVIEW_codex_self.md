# REVIEW（Codex 自审）— 906_efficient_solution_of_portfolio_optimiza

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本审查会话未参与此副本的策略编写。
- 审查时间：2026-11-28 05:57:47 CET（Europe/Oslo）
- 结论：PASS
- 复跑：沿用编排器的官方复跑，本会话未再次运行策略。编排器提供的命令为 `cd /workspace/codex_runs/quant_burn/review_runs/906_efficient_solution_of_portfolio_optimiza_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，开始于 2026-11-28 05:45:22 CET（Europe/Oslo），退出码 0，耗时 29 秒。日志为 `/workspace/codex_runs/quant_burn/review_runs/906_efficient_solution_of_portfolio_optimiza_self/codex_rerun_logs/rerun_20261128_054614.log`，实算 SHA-256 为 `831acd5f8f9b4cda307f33edd27e5b697e38acee3de231dbb63bc1ea21e912fa`，与 `backtest_results.md:8` 一致。开始时间、耗时及退出码与 `backtest_results.md:6` 一致。`backtest_results.md:5–7` 列的是原策略目录及原日志路径。审查副本中的 `logs/run_20261128_054522.log`、复跑日志与结果文件中的日志正文逐字节一致。

## 数字核对

`backtest_results.md:15–29` 与复跑日志全部 15 行一致。逐项核对了 IS、OOS、FULL 和 SPY 指标与 `RESULTS_JSON`。日志中的 IS 649 笔、OOS 159 笔，合计 808 笔，与 `backtest_results.md:9` 一致。成交按非零买卖份额计数，成交后更新份额和现金，随后产生持仓收益（`strategy.py:205–223`、`strategy.py:242–251`、`strategy.py:268–269`）。

```text
DATA_FETCHED_AT: 2026-11-28T04:42:28+00:00
PRICE_ADJUSTMENT: Yahoo Finance split-adjusted OHLC, explicit ex-date cash distributions
ROBUSTNESS (IS only):
risk_aversion=8.0 {"cagr": 0.10545532886073183, "ann_vol": 0.15974181552208785, "sharpe": 0.7078261998037991, "sharpe_excess": 0.663318789211155, "max_drawdown": -0.3087298842755237, "total_return": 2.159999956647748, "turnover": 5.3500367570323295, "n_trades": 603}
risk_aversion=12.0 {"cagr": 0.1053711070566472, "ann_vol": 0.15442006534068145, "sharpe": 0.7262908052215317, "sharpe_excess": 0.6802382896655264, "max_drawdown": -0.30903278376506216, "total_return": 2.1572381399107434, "turnover": 4.622377605863813, "n_trades": 687}
correlation_threshold=0.82 {"cagr": 0.10357930455990982, "ann_vol": 0.156015433255697, "sharpe": 0.710060243698885, "sharpe_excess": 0.6644996379360302, "max_drawdown": -0.30790778150830944, "total_return": 2.0990006317031855, "turnover": 4.794568336974049, "n_trades": 640}
correlation_threshold=0.88 {"cagr": 0.10308094272860391, "ann_vol": 0.1577453144585313, "sharpe": 0.7011304222779922, "sharpe_excess": 0.656063877261447, "max_drawdown": -0.30834872003267044, "total_return": 2.082978009790034, "turnover": 4.759101836084286, "n_trades": 666}
dense_full_universe {"cagr": 0.10752741618775996, "ann_vol": 0.15975983260042212, "sharpe": 0.7195405905001729, "sharpe_excess": 0.6750148620318803, "max_drawdown": -0.33663382003254005, "total_return": 2.228646718632188, "turnover": 5.973389562053028, "n_trades": 509}
PARAM_COMBOS_TRIED: 6
MODEL: median selected assets=6, median off-diagonal zero fraction=1.000
IS {"cagr": 0.10554020697015676, "ann_vol": 0.1565372107619541, "sharpe": 0.7195552440954105, "sharpe_excess": 0.674129478619541, "max_drawdown": -0.30827736940186135, "total_return": 2.162785526152029, "turnover": 4.91878635996581, "n_trades": 649}
OOS {"cagr": 0.13303788207125655, "ann_vol": 0.12867398509162084, "sharpe": 1.0352351106847726, "sharpe_excess": 0.6692002181978579, "max_drawdown": -0.13671431550830548, "total_return": 0.3651506006168519, "turnover": 5.217981415386672, "n_trades": 159}
FULL {"cagr": 0.11039666052861641, "ann_vol": 0.15192510235525775, "sharpe": 0.7655559297733754, "sharpe_excess": 0.6717944981851979, "max_drawdown": -0.30827736940186135, "total_return": 3.3176785606487345, "turnover": 4.97216547780794, "n_trades": 808}
BENCHMARK SPY {"is": {"cagr": 0.1349130845859361, "ann_vol": 0.16854482934095388, "sharpe": 0.8356665955531771, "sharpe_excess": 0.7935105900102551, "max_drawdown": -0.33648146118787936, "total_return": 3.273279526657217, "turnover": 0.10492722819655775, "n_trades": 46}, "oos": {"cagr": 0.2033959457269121, "ann_vol": 0.15470335459461748, "sharpe": 1.2739657205774573, "sharpe_excess": 0.9685866014671424, "max_drawdown": -0.18715032793572473, "total_return": 0.5862922300121698, "turnover": 0.012603445906780003, "n_trades": 10}, "full": {"cagr": 0.14683883339097492, "ann_vol": 0.16614429936372732, "sharpe": 0.9081317868770764, "sharpe_excess": 0.8223252829227881, "max_drawdown": -0.33648146118787936, "total_return": 5.778670109806427, "turnover": 0.08845582612894969, "n_trades": 56}}
RESULTS_JSON: {"strategy": "906_efficient_solution_of_portfolio_optimiza", "data_range": {"start": "2012-01-03", "end": "2025-12-31"}, "is": {"cagr": 0.10554020697015676, "ann_vol": 0.1565372107619541, "sharpe": 0.7195552440954105, "sharpe_excess": 0.674129478619541, "max_drawdown": -0.30827736940186135, "total_return": 2.162785526152029, "turnover": 4.91878635996581, "n_trades": 649}, "oos": {"cagr": 0.13303788207125655, "ann_vol": 0.12867398509162084, "sharpe": 1.0352351106847726, "sharpe_excess": 0.6692002181978579, "max_drawdown": -0.13671431550830548, "total_return": 0.3651506006168519, "turnover": 5.217981415386672, "n_trades": 159}, "full": {"cagr": 0.11039666052861641, "ann_vol": 0.15192510235525775, "sharpe": 0.7655559297733754, "sharpe_excess": 0.6717944981851979, "max_drawdown": -0.30827736940186135, "total_return": 3.3176785606487345, "turnover": 4.97216547780794, "n_trades": 808}, "benchmark": {"name": "SPY", "cagr": 0.14683883339097492, "ann_vol": 0.16614429936372732, "sharpe": 0.9081317868770764, "sharpe_excess": 0.8223252829227881, "max_drawdown": -0.33648146118787936, "total_return": 5.778670109806427, "turnover": 0.08845582612894969, "n_trades": 56, "is": {"cagr": 0.1349130845859361, "ann_vol": 0.16854482934095388, "sharpe": 0.8356665955531771, "sharpe_excess": 0.7935105900102551, "max_drawdown": -0.33648146118787936, "total_return": 3.273279526657217, "turnover": 0.10492722819655775, "n_trades": 46}, "oos": {"cagr": 0.2033959457269121, "ann_vol": 0.15470335459461748, "sharpe": 1.2739657205774573, "sharpe_excess": 0.9685866014671424, "max_drawdown": -0.18715032793572473, "total_return": 0.5862922300121698, "turnover": 0.012603445906780003, "n_trades": 10}, "full": {"cagr": 0.14683883339097492, "ann_vol": 0.16614429936372732, "sharpe": 0.9081317868770764, "sharpe_excess": 0.8223252829227881, "max_drawdown": -0.33648146118787936, "total_return": 5.778670109806427, "turnover": 0.08845582612894969, "n_trades": 56}}}
```

## 主要问题

1. **中｜固定 ETF 队列存在选择与幸存者偏差。** 九只原始行业 ETF 在预热开始前均已成立，名单当时可以列出。实际回测事后固定了这一产品系列，并要求每个标的在 SPY 有报价的日期均有有效开盘与收盘数据。代码遇到 ETF 缺价或退市会因校验失败中止，缺少退市清算、退场和新基金纳入机制。结果的适用范围是这组存续基金（`config.yaml:2–5`、`strategy.py:86–106`、`strategy.py:282–286`、`README.md:49`）。[发行人产品清单](https://www.ssga.com/library-content/products/fund-docs/etfs/apac/jp/spdr-product-list-japan.pdf)
2. **中｜公司行动与到账时间采用近似。** 副本的 Yahoo 缓存将 XLF 在 2016-09-19 的事件记录在 `Stock Splits` 字段，当日没有对应的现金分配。实际事件为向 XLF 持有人实物分派 XLRE。模拟沿用复权价格序列，未记入这笔 XLRE 应收份额，也未模拟持有或处置分派所得。若当时持有 XLF，持仓敞口与收益可能偏离实际路径，日志无法量化影响。普通现金分配在除息后固定延迟 60 个自然日，资金可能早于或晚于实际支付日可用（`strategy.py:94–106`、`strategy.py:226–248`、`config.yaml:16`、`README.md:27`、`README.md:51–52`）。[发行人税务文件](https://www.ssga.com/library-content/products/fund-docs/etfs/us/tax-documents/US-Form-8937-XLF-Signed-New.pdf) · [SEC 披露的实物分派记录](https://www.sec.gov/Archives/edgar/data/831001/000095010316018467/dp70757_424b2-1705.htm)
3. **中｜OOS 是事后划分的滚动留出段。** 稳健性变体只计算 IS，主策略连续模拟并在分界处保留持仓和现金，OOS 每月可用当时已结束的历史窗口。README 所称正式规格事先固定，在此副本中可确认的是程序直接读取固定配置、没有按 OOS 指标选参的逻辑，材料未提供配置冻结的时间证据。OOS 较短且分界取论文公开后的首个月初交易日（`config.yaml:5–8`、`strategy.py:273–278`、`strategy.py:321–347`、`README.md:39–50`）。[论文公开记录](https://arxiv.org/abs/2306.12639)
4. **低｜开盘成交模型简化了执行。** 模拟按各标的开盘价即时先卖后买，允许零碎份额，使用固定线性费用和滑点。逐笔滑点、价差变化、冲击、容量和税费未单独建模，README 已披露（`strategy.py:205–223`、`strategy.py:226–228`、`README.md:26`、`README.md:51`）。

## 数据与滞后

- 唯一行情来源是通过 `yfinance` 匿名获取的 Yahoo Finance 免费公开日线及公司行动，正式复跑沿用带 UTC 抓取时间的本地快照，缓存时间与日志首行一致。标的只含九只行业 ETF、SPY 和 BIL。入口中无 CRSP、WRDS、PERMNO、付费数据、加密货币抓取、经纪商接口或真实下单代码。BIL 收益只用于超额 Sharpe；SPY 基准用相同开盘成交与成本模型，并每月再投入可用现金（`strategy.py:41–82`、`strategy.py:254–269`、`strategy.py:281–286`、`strategy.py:303–317`、`strategy.py:349–356`、`config.yaml:2–4`、`README.md:24`）。[yfinance 项目说明](https://github.com/ranaroussi/yfinance)
- 样本预热从 2010-01-04 开始。IS 为 2012-01-03 至 2023-06-30，OOS 为 2023-07-03 至 2025-12-31。默认信号窗口止于成交前一交易日收盘，月初首个交易日开盘模拟成交。每边费用 2 bps、滑点 3 bps，均按开盘名义金额扣收，成本和换手口径与 README 一致（`config.yaml:5–16`、`strategy.py:183–200`、`strategy.py:205–228`、`strategy.py:273–278`、`README.md:25–28`）。
- 与论文和 README 核对后，MAD 正权重并集、保留强相关资产对应的协方差主子块、以及多头均值–方差目标均与所述方法一致。实现按有限权重网格筛选、在九只 ETF 上滚动运行，并求单个风险偏好下的权重。论文的个股实验、全前沿、LSTM 和大规模求解性能实验均超出结果范围，README 已交代这些改编（`strategy.py:109–180`、`README.md:7–11`、`README.md:54`）。[论文第 2–3 节](https://arxiv.org/pdf/2306.12639)

## 第二遍：滞后与幸存者偏差

- 重新沿行情、收益、目标、成交和估值路径检查。收益分母为 `closes.shift()`，第 `i` 日开盘的目标窗口最晚取 `i - lag`，入口强制 `lag >= 1`。MAD 与均值–方差都只接收这个窗口，未发现未来收益标签或全期统计量进入目标权重。成交用当日开盘，成交日收盘只在成交后的估值阶段进入模拟状态（`strategy.py:147–156`、`strategy.py:188–200`、`strategy.py:233–250`、`strategy.py:292–305`、`strategy.py:315–317`、`strategy.py:343–347`）。
- 代码没有前向填充、回填或插值来为执行补价。SPY 收盘列只以是否缺值来确定日历。若供应商漏报一整天，月初成交日期仍可能移位。本次缓存各数据行均有 SPY 收盘，各配置标的在这些日期均有开收盘。公司行动按除息日读取，代码没有公告时刻、首次可得时间或历史修订版本字段，因而无法排除数据供应商事后补录或修订造成的时点误差。固定分配到账延迟只限制现金再投入，当日新增应收不会用于当日开盘成交（`strategy.py:74–106`、`strategy.py:183–185`、`strategy.py:226–248`、`strategy.py:303–305`、`README.md:29`、`README.md:42`）。
- 名单可按预热开始前已成立的原始系列定义。程序使用基金自身历史价格，没有用事后标普 500 成分表回选个股，也没有回填 ETF 成立前价格。后来推出的 XLRE、XLC 不纳入这个固定篮子。全区间报价完整性和事后选定现存系列仍限制了对基金退场或行业覆盖变化的推断（`config.yaml:2–5`、`strategy.py:86–106`、`strategy.py:282–286`、`README.md:49`）。[发行人产品清单](https://www.ssga.com/library-content/products/fund-docs/etfs/apac/jp/spdr-product-list-japan.pdf)

## 成交数量检查

**通过。** `fill_at_open` 用期初持仓乘成交日开盘价加开盘可用现金求 `opening_value`，再用 `weights * opening_value / opening_prices` 求目标份额。目标与原份额的差额形成买卖数量，最小成交额门槛、名义金额和按现金缩减买入同样使用开盘价。可用现金包括先前已到期的应收和本次卖出净额。收盘估值 `value` 及 `previous_value` 只计算收益，不反馈到成交数量、成交名义金额或剩余买入量（`strategy.py:205–223`、`strategy.py:233–250`）。

## 参数敏感性

- 正式设定为 252 个交易日滚动窗口、MAD 收益权重网格 `[0, 0.25, 0.5, 1, 2, 4]`、绝对相关阈值 0.85、风险厌恶 10、月初调仓和 1 个交易日信号滞后。每边费用与滑点、分配到账延迟及固定 ETF 范围也会影响结果（`config.yaml:2–21`、`strategy.py:109–180`、`strategy.py:183–200`、`strategy.py:226–228`）。
- 官方日志记录正式规格与五个 IS 变体。风险厌恶系数改为 8 或 12 时，IS 年化收益约为 10.55% 或 10.54%，接近正式规格的 10.55%，年化换手则约为 5.35 或 4.62，正式值约为 4.92。相关阈值改为 0.82 或 0.88 时，IS 年化收益约为 10.36% 或 10.31%，夏普分别约为 0.710 或 0.701，正式值约为 0.720。局部扰动下收益变化有限，持仓和成本暴露仍受参数影响（`codex_rerun_logs/rerun_20261128_054614.log:4–11`、`strategy.py:321–347`）。
- 全标的密集协方差对照在 IS 的年化收益约为 10.75%，夏普与正式规格接近，最大回撤约为 −33.66%，正式规格约为 −30.83%。该对照同时撤掉 MAD 筛选和协方差稀疏化，无法单独归因。正式规格全样本诊断的入选数中位数为 6，非对角零值比例中位数显示为 1.000，说明典型调仓窗口基本按对角协方差定权。阈值跨过某个样本相关系数可同时改变整个补全块，MAD 网格变化也可改变候选集。现有检查未覆盖窗口、MAD 网格、执行滞后、费用或到账延迟的变化。仅采用官方日志与代码判断，未启动额外回测、探针或选参（`codex_rerun_logs/rerun_20261128_054614.log:8–11`、`strategy.py:109–180`、`strategy.py:343–361`）。

## 建议

- 将结论和表现限定在这组原始行业 ETF。官方日志中，主策略在 IS、OOS 和全样本的年化收益及两种夏普均低于 SPY，三个区间的最大回撤均较小（`codex_rerun_logs/rerun_20261128_054614.log:11–14`）。
- 补充预先冻结的 ETF 纳入与退出规则、独立交易日历和公告时点记录。按实际支付日与资产类型处理分派，对照发行人记录重建 XLF 实物分派事件。
- 后续如需评估脆弱性，在 IS 单独改变估计窗口、MAD 网格及成本假设，并分开衡量筛选与稀疏化的影响。留存参数冻结日期，将之后的评估期间留作 OOS。

# REVIEW（Codex 自审）— 635_ex_ante_and_scenario_conditional_value_o

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-27 19:00:53 CET（Europe/Oslo）
- 结论：PASS
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/635_ex_ante_and_scenario_conditional_value_o_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排器于 2026-11-27 18:56:36 CET（Europe/Oslo）启动，耗时 2 秒，退出码 0。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/635_ex_ante_and_scenario_conditional_value_o_self/codex_rerun_logs/rerun_20261127_185650.log`，实算 SHA-256 为 `970cecbab9457335cf6ff1828266408dbbab5dbc5f16cf828cd7608b15464baf`，与 `backtest_results.md:8` 一致。本会话复用这次正式复跑的日志，未再次运行回测。结果文件第 5、7 行记录原目录的命令和日志路径，运行起始时间、耗时、退出码及输出均一致。

## 数字核对

`backtest_results.md:15–35` 的日志块与复跑日志逐字节一致，亦与副本中的 `logs/run_20261127_185636.log` 一致。逐项核对 IS、OOS、FULL、SPY 基准及 `RESULTS_JSON`，数值一致。IS 有 302 笔、OOS 有 294 笔模拟成交，合计 596 笔，与结果文件第 9 行一致。成交数按非微小变动的资产成交腿计，基准在首个策略成交日开盘建仓一次。依据 `strategy.py:229–234,274–275,333–345`。

```text
PARAM_COMBOS_TRIED: 8
LOOKAHEAD_CHECK: earlier targets identical with truncated history; positive fill lag, delayed policy observations, open sizing and ex-date adjustment
IS: {"cagr": 0.022219572513546337, "ann_vol": 0.09019612439728916, "sharpe": 0.2888385399519148, "sharpe_excess": 0.20860501775781032, "max_drawdown": -0.21135164762295022, "total_return": 0.14074718421487908, "turnover": 8.126198765418696, "n_trades": 302}
OOS: {"cagr": 0.10931590440109962, "ann_vol": 0.11410564431146161, "sharpe": 0.9665571238340184, "sharpe_excess": 0.7377939700072589, "max_drawdown": -0.18027052498481144, "total_return": 0.8604425980446535, "turnover": 7.936063376302024, "n_trades": 294}
FULL: {"cagr": 0.06484880891417633, "ann_vol": 0.10285735906613938, "sharpe": 0.6624995921498988, "sharpe_excess": 0.5004908420631419, "max_drawdown": -0.21135164762295022, "total_return": 1.122294655112861, "turnover": 8.031194071320638, "n_trades": 596}
BENCHMARK: {"ticker": "SPY", "cagr": 0.13516966235686256, "ann_vol": 0.17334086624764145, "sharpe": 0.8184694850515122, "sharpe_excess": 0.7220282026211369, "max_drawdown": -0.33717263923504437, "total_return": 3.564764124223643, "turnover": 0.08341559037384087, "n_trades": 1}
RESULTS_JSON: {"strategy": "635_ex_ante_and_scenario_conditional_value_o", "data_range": {"start": "2014-01-02", "end": "2025-12-31"}, "is": {"cagr": 0.022219572513546337, "ann_vol": 0.09019612439728916, "sharpe": 0.2888385399519148, "sharpe_excess": 0.20860501775781032, "max_drawdown": -0.21135164762295022, "total_return": 0.14074718421487908, "turnover": 8.126198765418696, "n_trades": 302}, "oos": {"cagr": 0.10931590440109962, "ann_vol": 0.11410564431146161, "sharpe": 0.9665571238340184, "sharpe_excess": 0.7377939700072589, "max_drawdown": -0.18027052498481144, "total_return": 0.8604425980446535, "turnover": 7.936063376302024, "n_trades": 294}, "full": {"cagr": 0.06484880891417633, "ann_vol": 0.10285735906613938, "sharpe": 0.6624995921498988, "sharpe_excess": 0.5004908420631419, "max_drawdown": -0.21135164762295022, "total_return": 1.122294655112861, "turnover": 8.031194071320638, "n_trades": 596}, "benchmark": {"ticker": "SPY", "cagr": 0.13516966235686256, "ann_vol": 0.17334086624764145, "sharpe": 0.8184694850515122, "sharpe_excess": 0.7220282026211369, "max_drawdown": -0.33717263923504437, "total_return": 3.564764124223643, "turnover": 0.08341559037384087, "n_trades": 1}}
```

## 主要问题

1. **中｜固定存续样本。** `config.yaml:2–4` 固定产品名单，`strategy.py:315–324` 原样载入。README 已披露这是由存续产品构建的池（`README.md:30`），提交材料缺少样本起点当时的入选记录和退市处置规则。结果适用于所列固定资产，存在事后选样风险。
2. **中｜宏观数据版本。** `strategy.py:99–117,135–140` 使用当前 FRED 快照并加固定发布缓冲。观测日与 FOMC 公告日、政策生效日可有差异，事后勘误也可跨过该缓冲。当前快照可复现本次回测，逐日历史可得性仍需同期公告或历史版本留证。 [FRED 序列说明](https://fred.stlouisfed.org/series/DFEDTARU) · [FRED 实时版本说明](https://fred.stlouisfed.org/docs/api/fred/realtime_period.html)
3. **中｜README 的自查留证不足。** `README.md:38,40–41` 声称做过成交日收盘扰动、Yahoo 复权收益对照及 BIL 反向拆分抽查、OOS 输入扰动。提交脚本和日志没有这些检验的可核对过程或结果。代码内有成交间隔断言及 IS 截断集目标一致性检查，后者比较已构造的特征，覆盖范围限于目标生成（`strategy.py:246–251,347–356,389–391`）。
4. **低｜报价与数据溯源。** `strategy.py:82–93` 检查端点、重复日期和字段有效性，缺少交易所日历校验。若所有产品恰好缺同一交易日，行位滞后会跨过该日。另有 `DATA_FETCHED_AT` 字段实际报告两份缓存中较晚的文件修改时间，复制或改写缓存会影响该时间的含义（`strategy.py:96,117,330–331`）。

## 数据与滞后

- **数据来源。** 行情与分配来自 yfinance 的 Yahoo Finance 公开日线，宏观数据来自 FRED 的公开 `DFEDTARU` CSV，两条路径均免费且无需付费 API 或密钥（`strategy.py:66–117`）。标的是 SPY、EFA、IEF、GLD、VNQ、DBC 和 BIL（`config.yaml:2–4`）。代码没有 CRSP、WRDS、PERMNO、加密货币数据抓取、券商连接或下单接口。 [yfinance 文档](https://ranaroussi.github.io/yfinance/index.html) · [FRED 序列说明](https://fred.stlouisfed.org/series/DFEDTARU)
- **成交与成本。** 月首交易日收盘发信号，下一交易日开盘模拟成交。佣金 5 基点加滑点 5 基点，每条买卖腿按名义金额扣费。SPY 基准的首次买入同费率。模型允许分数单位，以已知除息分配额提前计入理论再投资，并以开盘价和固定基点成本近似成交，未单独模拟市场冲击、税费、部分成交及实际再投资时点（`config.yaml:10–13`、`README.md:28,31–32,51`、`strategy.py:120–132,217–234,295–297,342–345`）。
- **样本隔离。** 2009 年起预热，IS 估值区间为 2014-01-02 至 2019-12-31，OOS 为 2020 年至 2025 年。OOS 接续已有头寸，按同一配置滚动更新，扰动对照只使用 IS 子集。代码没有按 OOS 指标挑选参数的路径。提交材料可检查这次运行的切分，无法追溯默认参数和标的池最初选定的时间（`config.yaml:5–9,14–32`、`strategy.py:333–365,381–394`）。
- **论文与实现。** README 所述三类信念和先验来源与论文相符。实现将单资产、连续时间 CARA 问题改编为多资产月度均值–方差配置，以同政策状态下的历史超额收益作为辅助观测。分组结果是事后实现收益差，报告未计算论文的确定性等价或固定真实漂移情景。pykalman、PyPortfolioOpt 和 QuantConnect 是方法参考，策略由 NumPy 和 SciPy 执行（`README.md:11–24,36`、`strategy.py:23–27,143–161,192–213,370–379`）。 [论文第 2–5 节](https://arxiv.org/html/2610.14821v1) · [pykalman 文档](https://pykalman.readthedocs.io/en/latest/index.html) · [PyPortfolioOpt 二次效用](https://pyportfolioopt.readthedocs.io/en/latest/MeanVariance.html#pypfopt.efficient_frontier.EfficientFrontier.max_quadratic_utility) · [QuantConnect 滤波示例](https://www.quantconnect.com/docs/v2/research-environment/applying-research/kalman-filters-and-stat-arb)

## 第二遍：滞后与幸存者偏差

- **成交时序与标签。** 单独重读 `strategy.py:120–140,164–213,237–254,323–336`。价格样本止于信号日收盘，`fill = row + lag` 及执行断言约束成交至少晚一行。价格不做前填，缺失或非正开收盘会被拒绝（`strategy.py:82–93`）。宏观状态取信号日减两个日历日及此前的最近值，前填仅沿旧观测向后携带（`config.yaml:23`、`strategy.py:135–140`）。历史政策分组用区间起点的状态，匹配收益区间的终点不晚于近期窗口之前的截点（`strategy.py:172–175,182–183,197–205`）。未发现选用尚未实现的标签收益或同日收盘成交。
- **公告时间。** 抽查缓存中的 2015、2016 年首次加息行。CSV 在对应公告日已记录新上限，早于实施说明的生效日一天，代码加两日缓冲后才可取用（`data_cache/fred_DFEDTARU_2008-12-17_2025-12-31.csv:2556–2558,2920–2922`、`strategy.py:135–140`）。抽查未见提前使用，历史勘误风险仍在。 [2015 年 FOMC 实施说明](https://www.federalreserve.gov/newsevents/pressreleases/20151216a1.htm) · [2016 年 FOMC 实施说明](https://www.federalreserve.gov/newsevents/pressreleases/20161214a1.htm)
- **产品池。** `config.yaml:2–4` 的各产品均在预热前已成立，价格缓存首个交易日已有全部开收盘报价，末日仍有报价（`data_cache/yahoo_ohlc_actions_BIL_DBC_EFA_GLD_IEF_SPY_VNQ_2009-01-01_2025-12-31.csv:4,4279`）。未见成立前填价、区间内退市成交或用当前指数成分回填历史。当时的报价足以支持使用这些产品做固定候选池。提交材料未说明名单如何依据当时信息形成，也未纳入后来清盘的可比产品或定义退市后处理（`strategy.py:82–93,315–324`、`README.md:30`）。 [SPY](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-sp-500-etf-trust-spy) · [EFA](https://www.ishares.com/us/products/239623/ishares-msci-eafe-etf) · [IEF](https://www.ishares.com/us/literature/fact-sheet/ief-ishares-7-10-year-treasury-bond-etf-fund-fact-sheet-en-us.pdf) · [GLD](https://www.ssga.com/us/en/individual/etfs/spdr-gold-shares-gld) · [VNQ](https://advisors.vanguard.com/investments/products/vnq/vanguard-real-estate-etf) · [DBC](https://www.invesco.com/us/en/financial-products/etfs/invesco-db-commodity-index-tracking-fund.html) · [BIL](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 旧头寸以成交日开盘价 ÷（前收盘价 − 已知除息分配额）的比例标记至开盘（`strategy.py:120–132,243–250`）。`rebalance` 用开盘头寸和现金加总后的净值、前一信号日的权重及费率，求出扣费后可负担的目标名义金额。成交名义金额为目标与旧开盘头寸之差的绝对值，剩余现金也在该步骤确定。代码以金额记仓，隐含的分数份额可用同一开盘价折算（`strategy.py:217–234`）。成交日收盘价在定量完成后才经 `Close/Open` 进入日终估值（`strategy.py:132,250–254`）。据此单独改变该日收盘价，不会改变该笔成交名义金额、隐含份额或成交后现金。此结论来自数据依赖复核。

## 参数敏感性

核心参数为价格窗口 60 个交易日、年化超额漂移先验 4%、先验方差 0.09、对角收缩权重 0.20、决策期限 1 个月、风险厌恶系数 4 和单个风险资产目标权重上限 40%。宏观参数为两日发布缓冲、63 个交易日变化期、25 基点阈值、最多 120 个历史月度区间、至少 6 个匹配区间及默认精度 0.50。执行参数为月度调仓、滞后一交易日及每成交腿合计 10 基点（`config.yaml:10–32`、`strategy.py:164–213,295–297`）。

以下只采用复跑日志第 3–11、15 行的八组 IS 结果。超额 Sharpe 以 BIL 日收益为参照（`strategy.py:259–271,346,358–365`）。

| IS 对照 | CAGR | 超额 Sharpe |
| --- | ---: | ---: |
| 默认 | 2.22% | 0.2086 |
| 价格窗口 45 日 | 2.60% | 0.2508 |
| 价格窗口 75 日 | 1.51% | 0.1310 |
| 宏观精度 0.25 | 1.57% | 0.1378 |
| 宏观精度 0.75 | 2.57% | 0.2456 |
| 仅价格学习 | 1.23% | 0.1006 |
| 固定漂移信念 | 3.96% | 0.6095 |
| 双倍成本 | 1.39% | 0.1184 |

价格窗口、宏观精度及费用的有限扰动都明显改变净收益和超额 Sharpe。默认的 IS CAGR 和超额 Sharpe 高于仅价格学习。固定漂移对照保留滚动风险估计，IS 收益高于默认且回撤更浅。降息组按信号生效后的持有日计仅 83 日（复跑日志第 12 行），组内相邻日期可以共享同一月度信号。现有对照未覆盖先验、风险偏好、政策阈值的联动，也未给出扰动组合的 OOS 稳健性。本会话未另做探针、未调参。

## 建议

- 保留正式默认配置及日志。把 README 所列扰动、复权和拆分检查的可复核证据随版本归档，或按提交材料收窄表述。将缓存修改时间明确标记为修改时间。
- 后续研究应预先冻结定池规则，记录当时可用的产品及退市处置。将 FRED 的政策变动与同期 FOMC 公告或按历史版本保存的资料核对，并加交易所日历校验。
- 保留固定漂移及双倍费用作为对照。若要继续评估宏观信号的增量，预先确定检验规则并用新的留出期评估。

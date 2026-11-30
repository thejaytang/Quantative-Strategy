# REVIEW（Codex 自审）— 838_neural_functionally_generated_portfolios

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写所审策略副本。
- 审查时间：2026-11-28 04:15:15 CET (Europe/Oslo, UTC+0100)
- 结论：PASS
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/838_neural_functionally_generated_portfolios_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排器记录开始于 2026-11-28 04:11:35 CET（Europe/Oslo），退出码 0，耗时 25 秒。本会话复用该次官方日志 `/workspace/codex_runs/quant_burn/review_runs/838_neural_functionally_generated_portfolios_self/codex_rerun_logs/rerun_20261128_041203.log`。实算 SHA-256 为 `26d0ab679e8bd6dfa63e371fdf25a52781721eb3a627cffbd4d938a33fb4eb9e`，与编排器提供值、`backtest_results.md:8` 及副本内归档日志一致。指标、开始时间、耗时和退出码均与 `backtest_results.md:6–27` 一致。命令和路径的记录差异见主要问题第 5 项。

## 数字核对

`backtest_results.md:15–27` 的日志块与复用日志按字节一致。样本内、样本外、全样本和 DWP 基准的独立指标行与 `RESULTS_JSON` 逐字段一致。策略样本内有 160 笔模拟成交，样本外有 140 笔，合计 300 笔，吻合 `backtest_results.md:9`。代码对开盘成交金额变动超过数值容差的标的逐一计数，并在任一报告期间无模拟成交时中止。`strategy.py:275–282`、`strategy.py:297–310`、`strategy.py:392–402`。

```text
DATA_FETCHED_AT: 2026-11-28T03:07:57+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted Open/Close and ex-date cash dividends for valuation; rebased Adj Close total-return proxy for signals and BIL
ROBUSTNESS (IS only)
lookback=180 capped_fits=1 {"cagr": 0.09364737609614204, "ann_vol": 0.2891248325080626, "sharpe": 0.4541798786061977, "sharpe_excess": 0.43754036886252035, "max_drawdown": -0.35793476649893896, "total_return": 0.2700684153461814, "turnover": 3.0607963034903594, "n_trades": 160}
lookback=220 capped_fits=1 {"cagr": 0.10253741943477324, "ann_vol": 0.28911414455458906, "sharpe": 0.4821983884579106, "sharpe_excess": 0.46554628570321316, "max_drawdown": -0.3577065959584901, "total_return": 0.2978279684771823, "turnover": 2.68494715334504, "n_trades": 160}
friction_multiplier=2 {"cagr": 0.08904016781265911, "ann_vol": 0.28863763478974375, "sharpe": 0.4398562810439005, "sharpe_excess": 0.4231909341311267, "max_drawdown": -0.36806722753291043, "total_return": 0.2558296391817083, "turnover": 2.8797671057875154, "n_trades": 160}
OPTIMIZER_CAPPED_FITS: IS_SIGNALS=1 FROZEN_MODEL=0
PARAM_COMBOS_TRIED: 4
IS {"cagr": 0.09217893289602008, "ann_vol": 0.2886897011526515, "sharpe": 0.4498008229039479, "sharpe_excess": 0.4331338131062709, "max_drawdown": -0.36669275875285157, "total_return": 0.26551922349743595, "turnover": 2.8804553389011374, "n_trades": 160}
OOS {"cagr": 0.2720769957602034, "ann_vol": 0.21759248497786973, "sharpe": 1.214269075484728, "sharpe_excess": 0.9902769631467208, "max_drawdown": -0.2529222564437851, "total_return": 0.7250992659865618, "turnover": 0.1329176030031091, "n_trades": 140}
FULL {"cagr": 0.17135572957232847, "ann_vol": 0.2584303150833524, "sharpe": 0.7411123418338481, "sharpe_excess": 0.6444106672735211, "max_drawdown": -0.3805070297331822, "total_return": 1.1831462835473072, "turnover": 1.6193266835974607, "n_trades": 300}
BENCHMARK DWP p=0.5 {"cagr": 0.19835808203433625, "ann_vol": 0.2701166319775728, "sharpe": 0.8049794744818257, "sharpe_excess": 0.7125149853338906, "max_drawdown": -0.43497864965365074, "total_return": 1.443112243245226, "turnover": 0.45049363801174314, "n_trades": 300}
RESULTS_JSON: {"strategy": "838_neural_functionally_generated_portfolios", "data_range": ["2020-05-01", "2025-04-11"], "is": {"cagr": 0.09217893289602008, "ann_vol": 0.2886897011526515, "sharpe": 0.4498008229039479, "sharpe_excess": 0.4331338131062709, "max_drawdown": -0.36669275875285157, "total_return": 0.26551922349743595, "turnover": 2.8804553389011374, "n_trades": 160}, "oos": {"cagr": 0.2720769957602034, "ann_vol": 0.21759248497786973, "sharpe": 1.214269075484728, "sharpe_excess": 0.9902769631467208, "max_drawdown": -0.2529222564437851, "total_return": 0.7250992659865618, "turnover": 0.1329176030031091, "n_trades": 140}, "full": {"cagr": 0.17135572957232847, "ann_vol": 0.2584303150833524, "sharpe": 0.7411123418338481, "sharpe_excess": 0.6444106672735211, "max_drawdown": -0.3805070297331822, "total_return": 1.1831462835473072, "turnover": 1.6193266835974607, "n_trades": 300}, "benchmark": {"cagr": 0.19835808203433625, "ann_vol": 0.2701166319775728, "sharpe": 0.8049794744818257, "sharpe_excess": 0.7125149853338906, "max_drawdown": -0.43497864965365074, "total_return": 1.443112243245226, "turnover": 0.45049363801174314, "n_trades": 300}}
```

## 主要问题

1. **严重度 高｜幸存者和股票池选择偏差。** AAPL、MSFT、GOOG、AMZN、META 来自样本结束后的论文名单。样本内和样本外共用这份名单，未按历史日期重建可选证券，也未纳入退市样本。样本外数字只反映这个后见选定篮子，无法据此估计事前选股规则的表现。README 已披露该限制。`config.yaml:2`、`strategy.py:124–128`、`strategy.py:150–165`、`README.md:43–45`。[论文 v1 第 3.2 节](https://arxiv.org/html/2506.19715v1)
2. **严重度 中｜原论文撤稿，训练与执行频率不同。** 撤稿说明指出论文版本有误。论文 v1 使用 ICNN、Adam 和随后 20 个交易日的滚动评估。代码保留乘法生成权重公式，使用逐股起点归一化的价格代理、单层正凹 Softplus 生成函数和有界 L-BFGS-B，样本外固定模型参数。论文式 (3.3) 写的是 L2 范数，代码使用逐期权重平方和。训练目标按滞后信号计算无摩擦的开盘至次日开盘相对增长，实际回测按月调仓并扣除摩擦。README 已说明这些主要改动。`strategy.py:172–181`、`strategy.py:186–227`、`strategy.py:230–257`、`strategy.py:372–375`、`README.md:11–15`、`README.md:42`。[论文 v1 第 3.1–3.2 节](https://arxiv.org/html/2506.19715v1) · [arXiv 撤稿记录](https://arxiv.org/abs/2506.19715)
3. **严重度 中｜样本外缺少同期基准指标。** 全样本策略 CAGR 为 17.14%，低于同池、同成本 DWP 的 19.84%，策略最大回撤较小。日志只提供 DWP 全样本指标，无法用它判断样本外的 27.21% CAGR 是否跑赢同期 DWP。`strategy.py:375–403`、`codex_rerun_logs/rerun_20261128_041203.log:10–12`。
4. **严重度 低｜行情完整性检查有缺口。** README 说缺失行情会中止。代码能发现空值、无效价和单标的漏日，但若所有标的一起缺失某个区间内部的交易日，共同日历及首尾检查可能放过该缺口，月初调仓日期也可能随之推迟。`strategy.py:150–170`、`strategy.py:230–236`、`README.md:46`。
5. **严重度 低｜运行记录的文件定位。** 结果文件列出策略归档目录的命令和日志路径，并预告 `REVIEW_codex_self.md`。编排器报告的运行目录是审查副本，本次审查文件按要求命名为 `REVIEW_OUT.md`。复跑日志正文没有记录工作目录，路径差异不影响哈希或数字核对。`backtest_results.md:4–8`。

## 数据与滞后

- 本配置只用 Yahoo Finance 的免费公开日行情与公司行动数据。缓存缺失时，代码通过 yfinance 的 `PriceHistory` 访问 Yahoo Finance 的两个 Chart 主机，无账户或密钥参数。实读副本六份缓存，日期一致，开盘、收盘及复权收盘均为正且有限，最新缓存抓取时间与日志一致。BIL 复权日收益仅进入超额夏普。代码中无 CRSP、WRDS、PERMNO、付费行情接口、加密货币抓取、经纪商 API 或实盘下单路径。`config.yaml:2–7`、`strategy.py:30–99`、`strategy.py:150–183`、`strategy.py:314–330`、`strategy.py:334–338`。[Yahoo Finance 历史行情说明](https://help.yahoo.com/kb/finance/historical-prices-adjusted-close-sln2311.html)
- 双边每笔按名义金额计收 5 bps 费用与 5 bps 滑点，合计 10 bps，直接从成交预算扣除。滑点以金额扣减模拟。DWP 走同一撮合函数。README 披露了分数单位、开盘同时结算以及市场冲击、流动性和容量等未建模约束。除息权益按旧持仓在日终计入估值，因无支付日而始终不参与再投资。`config.yaml:10–12`、`strategy.py:141–146`、`strategy.py:261–305`、`strategy.py:375–381`、`README.md:32–33`、`README.md:46`。
- 样本内为 2020-05-01 至 2022-12-30，各次调仓只用截至信号日的数据滚动拟合。样本外为 2023-01-03 至 2025-04-11，参数冻结在最后一个样本内交易日，新收盘信号继续更新。分界处资金与持仓连续，样本外从上期持仓起算。日期分段为事后设定。`config.yaml:4–9`、`strategy.py:239–258`、`strategy.py:339–356`、`strategy.py:372–395`、`README.md:30`、`README.md:44`。

## 第二遍：滞后与幸存者偏差

- **执行时序与标签。** 单独重读 `signal_pairs → neural_targets → backtest`。设调仓日为 `d`，默认只取 `d−1` 收盘信号，于 `d` 开盘成交。训练行以 `j−lag` 收盘为特征，标签使用 `j` 开盘至 `j+1` 开盘及 `j+1` 除息金额。末个标签结束于 `fit_at` 开盘，且 `fit_at≤signal<fill`。首个样本外成交在 2023-01-03 开盘，它的信号及拟合截止均在 2022-12-30。未发现同收盘成交、成交日收盘参与定量或标签越过训练截止。`strategy.py:129–131`、`strategy.py:230–257`、`strategy.py:297–307`、`strategy.py:339–349`、`strategy.py:372–375`。
- **报价与发布时间。** 按原行读取价格，无前填、后填或插值，BIL 的日变化明确禁用填充。逐股 `Adj Close` 除以该股预热首日值，信号日之后的公司行动对两日施加的共同复权因子会抵消。持仓、开盘价及股息使用一致的拆股单位。代码无财报、宏观数据或历史成分公布日的依赖，股息按除息日入账且不进入成交预算。回溯快照仅有抓取时间，无法逐笔核实当年行情发布或公司行动修订时点。`strategy.py:73–81`、`strategy.py:93–99`、`strategy.py:150–183`、`strategy.py:291–305`、`README.md:31–32`、`README.md:45`。[Yahoo Finance 复权说明](https://help.yahoo.com/kb/SLN28256.html)
- **股票池与 ETF。** 股票池无随时间生效的历史选股规则，固定使用论文列举且存续的公司。没有导入指数成分或用后来的成分表变更持仓。Yahoo 以 `META` 返回换码前的 `FB` 历史，发行人确认换码前后为同一类别股票，CUSIP 不变。BIL 于 2007-05-25 成立，早于预热，缓存覆盖至样本末日，只用于统计，样本中不存在 BIL 成立前的报价填补或退市后的持仓延续。本实现也没有一般性的上市纳入、退市清算或历史成分处理。`config.yaml:2–7`、`strategy.py:150–183`、`strategy.py:314–330`、`strategy.py:336–338`、`README.md:43–44`。[Meta 换码公告](https://investor.atmeta.com/investor-news/press-release-details/2022/Meta-Platforms-Inc.-to-Change-Ticker-Symbol-to-META-on-June-9/default.aspx) · [BIL 发行人资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 在成交日，代码先以当日 `Open` 将旧股数折算为持仓金额。`fill_at_open` 根据这些金额、可用现金、滞后目标权重和费用，用二分法求扣费后的目标投资金额，再由目标金额减去旧持仓金额求成交名义金额。新股数由目标金额除以同一开盘价求得，净买卖股数由新旧持仓差确定。成交当日 `Close` 在股数更新之后才用于日终净值与收益。`last_value` 和累计股息均未传入求解预算。该规则允许以成交日开盘定量，策略和 DWP 都符合。按同一开盘价定量、同时撮合属于已披露的模拟约定。`strategy.py:261–282`、`strategy.py:285–307`、`strategy.py:375–381`、`README.md:32–33`。

## 参数敏感性

主参数为 200 个交易日的训练窗口、0.002 集中度惩罚、80 次迭代上限、固定初始化与参数边界、月度调仓及 1 个交易日信号滞后。摩擦为每边费用和滑点各 5 bps，DWP 指数为 0.5。股票池、预热起点、样本内外分界和冻结拟合也会影响解释。`config.yaml:2–19`、`strategy.py:202–227`、`strategy.py:349–381`。

官方日志列出默认配置及三个仅限样本内的变体。表内为日志数字四舍五入。`codex_rerun_logs/rerun_20261128_041203.log:4–9`。

| 样本内配置 | CAGR | 超额夏普 | 年化双边换手 |
|---|---:|---:|---:|
| 默认 200 日 | 9.22% | 0.4331 | 2.8805 |
| 180 日 | 9.36% | 0.4375 | 3.0608 |
| 220 日 | 10.25% | 0.4655 | 2.6849 |
| 默认窗口、摩擦翻倍 | 8.90% | 0.4232 | 2.8798 |

调整训练窗口后，样本内 CAGR 和超额夏普仍为正，收益和换手幅度随窗口改变。摩擦翻倍后样本内 CAGR 与超额夏普均下降。默认配置和两个替代窗口各有一次样本内拟合因达优化器上限返回结果，冻结模型没有此类退出。集中度惩罚、初始化、迭代上限、分界、股票池和冻结机制的敏感性仍未知。样本外的高收益与低换手仅来自一次固定配置，结果对样本选择仍脆弱。本会话仅复用日志进行判断，未做额外参数试验。`strategy.py:205–227`、`strategy.py:355–375`、`codex_rerun_logs/rerun_20261128_041203.log:4–11`。

## 建议

保留「已回测」与作者自审标注，并在入库摘要中明确股票池为事后固定、论文已撤稿，以及全样本 CAGR 低于 DWP。后续研究优先补齐同区间基准、交易所交易日完整性检查，以及可按历史时点执行的证券入选、换码和退出规则，再以预先固定的样本内设置评估稳定性。`README.md:39–46`、`strategy.py:150–170`、`strategy.py:376–403`。

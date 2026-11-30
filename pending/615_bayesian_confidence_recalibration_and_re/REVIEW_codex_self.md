# REVIEW（Codex 自审）— 615_bayesian_confidence_recalibration_and_re

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话审阅由另一会话编写的策略副本。
- 审查时间：2026-11-27 18:38:34 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器的官方复跑。本会话未启动策略回测。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/615_bayesian_confidence_recalibration_and_re_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-27 18:29:13 CET（Europe/Oslo），耗时 5 秒，退出码 0。日志为 `/workspace/codex_runs/quant_burn/review_runs/615_bayesian_confidence_recalibration_and_re_self/codex_rerun_logs/rerun_20261127_182925.log`，实算 SHA-256 为 `0d680cd72e22f7bccd9eaf960c0650d68cc9aa6fd0ce2905d34252ffe332588a`。`backtest_results.md:5–8` 登记了原目录的命令和日志路径，时间、耗时、退出码、日志哈希及结果均一致。

## 数字核对

官方复跑的全部 13 行与 `backtest_results.md:15–27` 的代码块逐字节一致。`backtest_results.md:9` 的全样本 551 笔与日志一致，其中样本内 304 笔、样本外 247 笔。`n_trades` 按名义成交额超过阈值的 ETF 逐项计数，模拟成交会更新头寸和现金（`strategy.py:174–182,208–218,294–295`）。

```
DATA_FETCHED_AT: 2026-11-27T17:22:21+00:00
PRICE_ADJUSTMENT: yfinance auto_adjust total-return open and close (splits and distributions)
ROBUSTNESS IS confidence_z=0.8: {"cagr": 0.040200537411312354, "ann_vol": 0.12107333505130136, "sharpe": 0.3862877670395744, "sharpe_excess": 0.38213458658109956, "max_drawdown": -0.2306129149576448, "total_return": 0.3700386394664785, "turnover": 5.817372249144797, "n_trades": 316}
ROBUSTNESS IS confidence_z=1.2: {"cagr": 0.031042848543798796, "ann_vol": 0.10059368824856858, "sharpe": 0.3543504784187983, "sharpe_excess": 0.3495420197380073, "max_drawdown": -0.22878420070334193, "total_return": 0.27660240420429316, "turnover": 5.255285659256893, "n_trades": 276}
ROBUSTNESS IS inherited_within_vintage: {"cagr": 0.03417958264283061, "ann_vol": 0.11100109301962116, "sharpe": 0.35845666164345186, "sharpe_excess": 0.3540047610926324, "max_drawdown": -0.22149529896903453, "total_return": 0.30795834791051235, "turnover": 5.7315309026759005, "n_trades": 309}
IS: {"cagr": 0.03349036712268405, "ann_vol": 0.10966894345615155, "sharpe": 0.3553852631151918, "sharpe_excess": 0.3508918165348917, "max_drawdown": -0.22214727593597883, "total_return": 0.30101154266676855, "turnover": 5.633790313833074, "n_trades": 304}
OOS: {"cagr": 0.01565933431230726, "ann_vol": 0.1518373419587972, "sharpe": 0.17860541519022677, "sharpe_excess": 0.01863168583322441, "max_drawdown": -0.33781645063237, "total_return": 0.13201093877168613, "turnover": 4.755764444592865, "n_trades": 247}
FULL: {"cagr": 0.024540491149080967, "ann_vol": 0.13241588287942682, "sharpe": 0.2495908682273677, "sharpe_excess": 0.15607774166238647, "max_drawdown": -0.3378164506323732, "total_return": 0.472759297766989, "turnover": 5.194995576496577, "n_trades": 551}
BENCHMARK SPY IS: {"cagr": 0.1371020079999168, "ann_vol": 0.1462706481583886, "sharpe": 0.9518750177225122, "sharpe_excess": 0.9476649444993237, "max_drawdown": -0.1860548209677585, "total_return": 1.79081554088292, "turnover": 0.12506122789282254, "n_trades": 1}
BENCHMARK SPY OOS: {"cagr": 0.1424997328750639, "ann_vol": 0.19456067899065094, "sharpe": 0.7824198136284878, "sharpe_excess": 0.6574566461686141, "max_drawdown": -0.3371724729089587, "total_return": 1.8953489913311103, "turnover": 0.0, "n_trades": 0}
BENCHMARK SPY FULL: {"cagr": 0.13979633381924406, "ann_vol": 0.1720848419666412, "sharpe": 0.8468295145959697, "sharpe_excess": 0.7745261649350166, "max_drawdown": -0.3371724729089587, "total_return": 7.080384961286562, "turnover": 0.06256169278038066, "n_trades": 1}
PARAM_COMBOS_TRIED: 4
RESULTS_JSON: {"strategy": "615_ bayesian_confidence_recalibration_and_re", "data_range": ["2010-01-04", "2025-12-31"], "is": {"cagr": 0.03349036712268405, "ann_vol": 0.10966894345615155, "sharpe": 0.3553852631151918, "sharpe_excess": 0.3508918165348917, "max_drawdown": -0.22214727593597883, "total_return": 0.30101154266676855, "turnover": 5.633790313833074, "n_trades": 304}, "oos": {"cagr": 0.01565933431230726, "ann_vol": 0.1518373419587972, "sharpe": 0.17860541519022677, "sharpe_excess": 0.01863168583322441, "max_drawdown": -0.33781645063237, "total_return": 0.13201093877168613, "turnover": 4.755764444592865, "n_trades": 247}, "full": {"cagr": 0.024540491149080967, "ann_vol": 0.13241588287942682, "sharpe": 0.2495908682273677, "sharpe_excess": 0.15607774166238647, "max_drawdown": -0.3378164506323732, "total_return": 0.472759297766989, "turnover": 5.194995576496577, "n_trades": 551}, "benchmark": {"cagr": 0.13979633381924406, "ann_vol": 0.1720848419666412, "sharpe": 0.8468295145959697, "sharpe_excess": 0.7745261649350166, "max_drawdown": -0.3371724729089587, "total_return": 7.080384961286562, "turnover": 0.06256169278038066, "n_trades": 1}}
```

## 主要问题

1. **中**　固定池由九只早期且持续存续的行业 ETF 构成。结论限于这一资产池，历史上有持续报价也是完整面板的硬性条件。代码没有按当时信息维护上市和清盘记录，README 已披露幸存者与资产选择偏差（`config.yaml:2–4`、`strategy.py:65–78,187–188`、`README.md:46`）。
2. **中**　成交数量按预先生成的权重和记录的开盘报价即时求解，并假设各 ETF 能按相同报价以可分割份额成交。费率固定，模拟没有逐标的价差、开盘成交量、冲击和分配到账日约束。README 披露了这些执行假设中的开盘同价、可分割份额、固定摩擦和分配再投资（`strategy.py:166–182,208–213,275`、`README.md:29–31,46`）。
3. **低**　月末和成交日依赖行情表的日期行。完整性检查能拒绝单列缺价及超过七个日历日的缺口，整张表共同漏掉某个交易日仍可能通过检查，并因此移动月末信号或下一次成交（`strategy.py:65–78,193–197`）。
4. **低**　全样本及样本内的首日超额夏普计算，组合和 SPY 的首日收益从开盘建仓起计，扣减的 BIL 首日收益却含前收盘到首日开盘的一段。这段时间差通过首日超额收益进入样本内和全样本的超额夏普（`strategy.py:199–218,235–242,246–259,279–280,289–291`）。

论文、README 与源码的核心关系一致。代码用季度内固定似然协方差计算重标定与继承两种置信半宽，再解离散的多头配置。21 日预测期进入方差项。README 明示该实验省略了原论文的连续时间续值、内生研发和动态机制。`strategy.py:117–163,220–231`，`README.md:9–15`。[原论文](https://arxiv.org/html/2609.03741v1)

## 数据与滞后

- 运行路径的行情仅来自免费公开的 Yahoo Finance 美元 ETF 日线，经 yfinance 获取或读取本地缓存。缓存首行抓取时刻与日志一致，字段为配置中 11 只 ETF 的复权开盘和收盘。本次以只读方式核对了缓存中的价格和日期。代码未接入 CRSP、WRDS、PERMNO、付费数据或加密货币行情，也没有券商接口或下单流程（`config.yaml:2–4`、`strategy.py:12–21,82–114,166–182,267–275`、`data_cache/prices_77c43058577699dd.csv:1–5`）。[yfinance 文档](https://ranaroussi.github.io/yfinance/index.html)
- 月末收盘信号使用截至当日的行业和 BIL 日线，默认下一交易日开盘成交。财报、宏观或指数成分公告均未进入信号，与组合收益同日对齐的 BIL 基准收益用于事后计算超额夏普（`config.yaml:9`、`strategy.py:185–195,208–231,246–259`）。
- 费用和滑点各为单边 5 bps，买卖名义金额之和按合计 10 bps 计提，BIL 同样纳入。SPY 仅首次开盘买入时扣相同费率，期末按市值计量（`config.yaml:10–11`、`strategy.py:166–179,235–242,275`、`README.md:29–31`）。
- 样本内为 2010-01-04 至 2017-12-29，样本外为 2018-01-02 至 2025-12-31。默认规格连续模拟后切分，样本外承接头寸与后验更新。三个对照只接收截至分割日的行情，正式输出直接取固定配置，无按指标选参的代码。两个区间均早于论文公开，样本外是历史时序留出（`config.yaml:5–8`、`strategy.py:278–302`、`README.md:28,35,40`）。[论文提交记录](https://arxiv.org/abs/2609.03741)

## 第二遍：滞后与幸存者偏差

- **执行、缺值与标签。** 第二次沿成交路径回读。月末索引配对到 `day + lag`，配置要求 `lag >= 1`。收益索引 `k` 止于第 `k+1` 行收盘，估计切片的右端 `day` 不包含在内，最新一笔收益止于信号日收盘。预测期只用于计算方差，没有未来收益标签。行情保留缺值并在校验时报错，无向前填充或向后填充路径。使用同日已结束的 ETF 日线，无额外滞后发布字段，缓存仅记录整批抓取时间，无法逐日复原当时的发布或更正时间（`strategy.py:40–42,65–78,92–97,109–114,134–144,185–231`）。
- **上市、清盘与成员资格。** 九只行业 ETF 可在预热前根据早期发行名单选出，BIL 和 SPY 也已成立。缓存从 2008-01-02 已有全部开收盘报价，无成立前填价。配置冻结了早期九只，未见有日期的事前选池记录，也未纳入后来成立的 XLRE 和 XLC。若有标的清盘或退市，完整面板检查会拒绝缺价，模拟无清算退出规则。持仓和基准取 ETF 自身历史价格，未用今天的指数成分回建历史组合。冻结原始名单在当时可实施，按全期持续报价或今天仍存续来筛选则需要事后信息（`config.yaml:2–5`、`strategy.py:65–78,185–191,235–243`、`README.md:46`、`data_cache/prices_77c43058577699dd.csv:2–5`）。[早期基金文件](https://www.sec.gov/Archives/edgar/data/1064641/000095013504000354/b49183s1e485bpos.txt)、[BIL](https://www.ssga.com/library-content/products/factsheets/etfs/us/factsheet-us-en-bil.pdf)、[SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy)、[XLRE](https://www.ssga.com/us/en/intermediary/etfs/state-street-real-estate-select-sector-spdr-etf-xlre)、[XLC](https://www.ssga.com/us/en/intermediary/etfs/state-street-communication-services-select-sector-spdr-etf-xlc)

## 成交数量检查

**PASS。** 成交日为 `D` 时，旧仓先乘以 `Open[D] / Close[D-1]` 得到开盘市值，再将开盘市值、既有现金、此前信号的目标权重和摩擦费率传给 `fill_at_open`。函数先解净可投资金额，再确定各 ETF 的成交后名义头寸（包括 BIL）、成交差额和剩余现金。隐含的份额变化由成交差额除以开盘价得到。开盘求解结束后才用 `Close[D]` 更新当日收盘市值。SPY 的首次投入金额只由费用率决定，开收盘比率用于其首日计价（`strategy.py:166–182,208–215,228–231,235–242`）。

yfinance 用同日复权收盘与收盘的比率缩放开盘。按 Yahoo 公布的乘数规则，成交日以后的调整因子在同一标的的开盘与前收盘比值中抵消，当日除息调整使用前收盘和分配额。因此该比值的经济含义不依赖成交日收盘。复权缓存保留的是事后快照，日线更正仍有影响（`strategy.py:92–97,188–191,208–213`、`README.md:39,46`）。[yfinance 复权实现](https://raw.githubusercontent.com/ranaroussi/yfinance/main/yfinance/utils.py)、[Yahoo 调整规则](https://help.yahoo.com/kb/SLN28256.html)

## 参数敏感性

- 主参数是置信宽度 `z=1.0`、252 日回看、3/6/9/12 月重建、协方差向对角线收缩 0.20、先验上限 126 个等效观测日、21 日预测期、风险厌恶 5.0、权重变动罚项 0.02，以及月末再平衡、1 个交易日滞后和固定执行摩擦（`config.yaml:9–23`、`strategy.py:117–148,193–195,220–231,273–287`）。
- 日志包含默认规格和三个样本内对照。`z` 从 0.8 提到 1.2 时，样本内年化收益约从 4.02% 降到 3.10%，年化波动约从 12.11% 降到 10.06%，交易笔数从 316 降到 276，两端最大回撤分别约为 −23.06% 和 −22.88%。默认 `z=1.0` 的年化收益约 3.35%，继承方案约 3.42%，两者样本内超额夏普分别约为 0.351 和 0.354。这些结果显示置信宽度会改变风险敞口和换手。在这组对照中，默认重标定的样本内年化收益与超额夏普均略低于继承方案（复用日志第 3–6 行）。
- 回看、重建频率、协方差收缩、先验上限、预测期、风险厌恶、权重罚项和执行摩擦均缺少其他设定的日志对照。根据优化式，置信下界和多头边界共同决定行业能否入选，其他参数的小变动也可能改变持仓和 BIL 比重。默认样本外年化收益约 1.57%，超额夏普约 0.019，SPY 同期年化收益约 14.25%。样本外只有默认规格的策略结果，无法从中确定参数变化的影响。未追加探针或根据样本外表现选参（`strategy.py:117–163,278–309`，复用日志第 7、10、12 行）。

## 建议

1. 将结果限定为固定九只 ETF、复权价格和开盘同价执行假设下的历史模拟。若扩展资产池，先记录当时可知的纳入、退出、清盘和所需历史长度规则，并以独立交易所日历核对行情日。
2. 如需后续研究，在样本内预先约定少量回看、重建频率、风险系数和摩擦设定，同时比较 BIL 与同一 ETF 池的简单基准。可用前收盘定量或开盘公布后成交的执行对照，检验同时按开盘报价定量和成交的影响。

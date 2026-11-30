# REVIEW（Codex 自审）— 722_worst_case_values_of_target_semi_varianc

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-27 19:30:31 CET (+0100)（Europe/Oslo）
- 结论：PASS
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/722_worst_case_values_of_target_semi_varianc_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排器记录的开始时间为 2026-11-27 19:27:17 CET（Europe/Oslo），耗时 9 秒，退出码 0。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/722_worst_case_values_of_target_semi_varianc_self/codex_rerun_logs/rerun_20261127_192832.log`，实算 SHA-256 为 `cc2980ad1656325929f51afc0b3ffb295b9577e342d313ffa106b047b3f04a35`，与 `backtest_results.md:6-8` 一致。本会话复用官方日志，未另起回测。日志首行保留原目录的警告路径，与结果文件内嵌日志一致。

## 数字核对

结果文件的完整内嵌日志逐行一致，副本中的 `logs/run_20261127_192717.log` 与复跑日志逐字节一致。另核对了 `RESULTS_JSON` 与各分段策略和等权指标行，以及结果摘要的全样本成交笔数（`backtest_results.md:9,15-33`，`codex_rerun_logs/rerun_20261127_192832.log:5-19`）。全样本 565 笔等于样本内 304 笔加样本外 261 笔。每笔按发生名义金额变动的标的计数，成交更新持仓和现金并扣费（`strategy.py:244-266,281-291,310-311`）。

```text
ROBUSTNESS (IS ONLY)
lookback_210: {"cagr": 0.08534789359254003, "ann_vol": 0.06944721518237378, "sharpe": 1.2142437868929257, "sharpe_excess": 1.1754552462894754, "max_drawdown": -0.09729354244584021, "total_return": 0.9230348510451811, "turnover": 1.0725511822240594, "n_trades": 311}
lookback_294: {"cagr": 0.08952094451342685, "ann_vol": 0.06883025456542731, "sharpe": 1.2802845514027426, "sharpe_excess": 1.2412150130563386, "max_drawdown": -0.0809879014026279, "total_return": 0.9828671865607546, "turnover": 0.7328194804225836, "n_trades": 301}
floor_buffer_100bps: {"cagr": 0.08200346925456659, "ann_vol": 0.06958769177829822, "sharpe": 1.1675687368610341, "sharpe_excess": 1.128757840166017, "max_drawdown": -0.10671232115429574, "total_return": 0.8762293014299993, "turnover": 0.8721685749122823, "n_trades": 307}
floor_buffer_300bps: {"cagr": 0.08527749308815302, "ann_vol": 0.06863394502182393, "sharpe": 1.2268697858230146, "sharpe_excess": 1.187608188823902, "max_drawdown": -0.07935165427249902, "total_return": 0.922039163619059, "turnover": 0.8189361608587629, "n_trades": 304}
double_execution_cost: {"cagr": 0.08304967642571048, "ann_vol": 0.06904725706028486, "sharpe": 1.1901671276245143, "sharpe_excess": 1.1510911217712787, "max_drawdown": -0.09492455481184625, "total_return": 0.8907627658342798, "turnover": 0.8573945803764209, "n_trades": 304}
arbitrary_moment_set: {"cagr": 0.08410508664742955, "ann_vol": 0.06900567507336348, "sharpe": 1.2049618789293983, "sharpe_excess": 1.1658803323272073, "max_drawdown": -0.09137060421945853, "total_return": 0.9055237608704214, "turnover": 0.8798285930091942, "n_trades": 304}
IS: {"cagr": 0.08351412315210083, "ann_vol": 0.06904845375057525, "sharpe": 1.196358909687701, "sharpe_excess": 1.1572838269397139, "max_drawdown": -0.09444588502208973, "total_return": 0.897246160145839, "turnover": 0.8574810934505548, "n_trades": 304}
BENCHMARK MONTHLY EQUAL WEIGHT IS: {"cagr": 0.0823986187087975, "ann_vol": 0.08100891897013797, "sharpe": 1.018080087469712, "sharpe_excess": 0.9834905019399809, "max_drawdown": -0.0888267227447973, "total_return": 0.8817070234873758, "turnover": 0.42720343376492836, "n_trades": 384}
OOS: {"cagr": 0.1037505844310278, "ann_vol": 0.10734116752719215, "sharpe": 0.973496338936712, "sharpe_excess": 0.7380568026842463, "max_drawdown": -0.23446100663480474, "total_return": 0.9925816870260751, "turnover": 1.0620590088366357, "n_trades": 261}
BENCHMARK MONTHLY EQUAL WEIGHT OOS: {"cagr": 0.14494291098953926, "ann_vol": 0.12402026370517887, "sharpe": 1.1536665129572268, "sharpe_excess": 0.9498143935032152, "max_drawdown": -0.2557592929837328, "total_return": 1.5736752765881952, "turnover": 0.3331122836062323, "n_trades": 336}
FULL: {"cagr": 0.09290978527731708, "ann_vol": 0.08898053619648379, "sharpe": 1.0431526900048722, "sharpe_excess": 0.8945057636931075, "max_drawdown": -0.2344610066348073, "total_return": 2.7804179544870915, "turnover": 0.9529363243836148, "n_trades": 565}
BENCHMARK MONTHLY EQUAL WEIGHT FULL: {"cagr": 0.11114461552661603, "ann_vol": 0.10333344121962426, "sharpe": 1.0717862661017064, "sharpe_excess": 0.9433940890466861, "max_drawdown": -0.25575929298373223, "total_return": 3.8429028441318493, "turnover": 0.38330088225928016, "n_trades": 720}
PARAM_COMBOS_TRIED: 7
```

## 主要问题

1. **中｜固定资产池的事后选择。** 四只基金贯穿全段，代码要求每只基金的完整报价，缺失即停止，且未建模退市或清盘。README 已披露偏差。结果适用于这组预设基金，对按历史时点可选基金重建的组合表现不构成证据（`config.yaml:2`，`strategy.py:77-90,101-115`，`README.md:41`）。
2. **中｜开盘执行与分派再投资近似。** 模拟用同批开盘价给所有标的定量和成交，允许分数份额并即时净额融资，固定滑点不随成交规模变化。用已形成的开盘价算出的数量未必赶得上该次开盘集合竞价。除息日还会在实际派付前按开盘价再投分派，未单独扣除这笔隐含买入的摩擦（`strategy.py:154-161,244-266,275-288`，`README.md:25-26,41`）。[NYSE 开盘竞价规则](https://www.nyse.com/trade/auctions) · [Invesco QQQ 分派的除息日及支付日](https://www.invesco.com/us/en/financial-products/etfs/invesco-qqq-trust-series-1.html)
3. **低｜扰动测试缺少随附记录。** README 记载了价格、短债报价、拆股和样本切分扰动测试。官方日志记录的是回测汇总与变体指标，未给出这些测试的输出。本次成交时点和样本边界的判断依据为代码路径（`README.md:37`，`strategy.py:347-391`，`codex_rerun_logs/rerun_20261127_192832.log:3-19`）。
4. **低｜读取缓存的参数已弃用。** 日志含有 `float_precision` 的 Pandas 弃用警告。此次退出码为 0，今后升级依赖时需留意缓存读取和数值复现（`strategy.py:109-115`，`codex_rerun_logs/rerun_20261127_192832.log:1-2`）。

论文与 README 的模型描述相符。将论文中的损失取负换回收益后，默认目标对应定理 3.1。约束使非负缺口变量在最优解等于 `max(目标收益 − 估计组合均值, 0)`，取消对称性时对应命题 2.2 的两矩上界。ETF、月度调仓、滞后短债目标和带可行性上限的收益下限是 README 明示的改编。论文第 6 节的起点、初始窗口与后续回看长度存在时序歧义，代码采用自己定义的窗口和成交日（`strategy.py:172-214,217-238`，`README.md:7-13`）。[论文 v2 第 2、3、5、6 节](https://arxiv.org/html/2410.01732v2)

## 数据与滞后

- 唯一的联网取数路径为 `yfinance` 的免费公开 Yahoo Finance 日线。SPY、QQQ、TLT、GLD 提供持仓和信号所需的价格及公司行动，`^IRX` 提供 13 周国库券报价，BIL 仅进入事后的超额夏普计算。复跑日志的取数时间与随附缓存首行一致。源码中未发现付费 API、CRSP、WRDS、PERMNO、加密货币抓取、券商接口或对外下单路径（`config.yaml:2-4`，`strategy.py:30-46,101-140,294-311,360-373`，`codex_rerun_logs/rerun_20261127_192832.log:1-4`）。[Yahoo Finance 短债历史报价](https://finance.yahoo.com/quote/%5EIRX/history/)
- 信号使用月末收盘及此前的滚动收益，默认在下一交易日开盘执行。费率与 README 一致，买卖各按成交金额扣 2 个基点费用和 3 个基点滑点，含首次建仓。以相同的调仓时点、费率和估值构建等权对照（`config.yaml:10-17`，`strategy.py:217-238,244-288,360-365`，`README.md:24-27`）。
- 2009-01-02 起预热，IS 为 2011-01-03 至 2018-12-31，OOS 为 2019-01-02 至 2025-12-31。默认配置连续运行并按日期报告，六个变体只在截到 IS 末日的数据上运行。代码中未见用 OOS 指标挑选配置的分支。现有材料支持历史分段，未提供规格在观察 OOS 前已锁定的记录（`config.yaml:5-8,19-25`，`strategy.py:347-387`，`README.md:24,34-41`）。

## 第二遍：滞后与幸存者偏差

- **信号与标签。** 月份切换仅用交易日期定位月末。估计切片截至信号日收盘，成交索引至少后移一交易日，日内收盘估值发生在开盘调仓之后。未发现同一收盘信号同一收盘成交、未来收益标签进入优化，或 BIL 同期收益回流进权重的路径（`strategy.py:217-241,281-291,331-336,360-373`）。
- **报价与发布时间。** ETF 价格缺失会报错，未填补成交价。`^IRX` 的 `ffill` 只取同日或此前观测，再后移一股票交易日，按原报价日期限制为 14 个自然日。月末信号因此只用至少滞后一交易日的报价。缓存只有观测日期和整批抓取时间，无法逐条追溯实际发布时间或事后修订。开盘计入的分派以除息日可知金额为假设，现金到账近似见主要问题第 2 项（`config.yaml:13-15`，`strategy.py:77-98,109-115,127-139,154-169,231-237`）。
- **资产池。** 发行方资料显示 SPY、QQQ、TLT、GLD 均在预热前成立，缓存预热首日已有各自开收盘价。代码直接使用基金行情，没有按今日指数成分回选股票，也没有把上市前价格填入。该名单可以在当时被指定，但材料未给出当时形成名单的规则或记录。全区间完整性校验不能替代逐期资格筛选及清盘处理，固定幸存名单的偏差仍在（`config.yaml:2,5`，`strategy.py:77-90,101-115,217-222`）。[SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [QQQ](https://www.invesco.com/us/en/financial-products/etfs/invesco-qqq-trust-series-1.html) · [TLT](https://www.ishares.com/us/products/239454/ISHARES-20-YEAR-TREASURY-BOND-ETF) · [GLD](https://www.ssga.com/us/en/intermediary/etfs/spdr-gold-shares-gld)

## 成交数量检查

**PASS。** 对成交日 `d`，旧持仓先按 `(Open[d] + Distribution[d]) / Close[d−1]` 更新至开盘价值。以更新后的持仓和现金为预算，将前一交易日信号权重按统一比例缩放至足以扣除买卖费，目标名义金额与开盘持仓的差额就是成交名义金额。隐含份额变动为该差额除以 `Open[d]`。成交后才乘 `Close[d] / Open[d]` 做收盘估值。当日收盘和更晚价格均未进入该次成交数量、名义金额或扣费后的目标余额（`strategy.py:154-161,225-238,244-266,275-289`）。

## 参数敏感性

- 主参数是 252 交易日估计窗口、对称分布假设、200 个年化基点的收益下限缓冲，以及月调仓、信号和报价各滞后一交易日、报价最长 14 自然日、单边 2 基点费用加 3 基点滑点。固定 ETF 池和长仓满投约束也决定结果适用范围（`config.yaml:2-4,10-25`，`strategy.py:184-214,217-238`）。
- 官方 IS 日志的默认 CAGR 为 8.35%，年化买卖合计换手为 85.75%。210 日和 294 日窗口的 CAGR 分别为 8.53% 和 8.95%，换手分别为 107.26% 和 73.28%。缓冲改为 100 和 300 基点时，最大回撤分别为 −10.67% 和 −7.94%，默认是 −9.44%。双倍成本下 CAGR 为 8.30%，取消对称假设时为 8.41%。这些是官方日志的四舍五入值。窗口长度明显影响换手，收益下限影响回撤，双倍成本对样本内 CAGR 的影响较小（`codex_rerun_logs/rerun_20261127_192832.log:6-12`）。
- 单因素结果只覆盖这些样本内变体，尚无证据说明资产池、调仓频率或报价滞后改变时仍有同样表现。默认规格 OOS 的 CAGR 为 10.38%、超额夏普为 0.738，低于月度等权的 14.49% 和 0.950。默认最大回撤为 −23.45%，等权为 −25.58%。较小的回撤未转化为更高的超额夏普。本审查仅用该 OOS 对照评价已回测的规格，未做额外探测或据此选参（`codex_rerun_logs/rerun_20261127_192832.log:14-15`）。

## 建议

保留现有配置与等权对照。若继续评估这套模型，先锁定按历史时点可得的 ETF 纳入及退市规则，并保留报价和分派的首次可用时间。随后用除息应收与实际派付分别记账，比较前收盘定量或开盘后成交对执行结果的影响。将 README 所述扰动检查的输出随回测留档。

# REVIEW（Codex 自审）— 629_non_asymptotic_analysis_of_sgld_with_dis

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。审查在与编写策略分开的会话完成，本会话未编写策略副本。
- 审查时间：2026-11-27 18:50:52 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器在副本上的官方复跑，本会话未重跑。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/629_non_asymptotic_analysis_of_sgld_with_dis_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始时间为 2026-11-27 18:46:00 CET（Europe/Oslo），耗时 29 秒，退出码 0。日志为 `/workspace/codex_runs/quant_burn/review_runs/629_non_asymptotic_analysis_of_sgld_with_dis_self/codex_rerun_logs/rerun_20261127_184655.log`。实算 SHA-256 为 `0c6bd600f2a7fa4f220aee54d883c9974db3b66c43dab02be2f3a779cd4bf359`，与 `backtest_results.md:8` 一致，报告内嵌日志逐字一致。

## 数字核对

`backtest_results.md:15–33` 的 19 行与复跑日志逐字节相同，副本内的 `logs/run_20261127_184600.log` 也逐字节相同。报告头部 `backtest_results.md:9` 的全样本 1,920 笔与日志一致，等于样本内 1,200 笔加样本外 720 笔。`RESULTS_JSON` 的三段指标和全样本基准均与各分项日志一致。`n_trades` 来自超过门槛的模拟成交金额，包含首次建仓，说明两个分段均发生了成交。`strategy.py:184–193`、`strategy.py:203–211`、`strategy.py:228–229`。

```text
PARAM_COMBOS_TRIED: 6
EXECUTION: 1-session signal lag; first fill 2010-01-04 open; 2bps cost + 3bps slippage
BENCHMARK: monthly equal weight, identical universe, fill dates and friction
RISK_FREE: BIL total return over the same daily measurement interval
IS: {"cagr": 0.04563228159778521, "ann_vol": 0.04703075263487557, "sharpe": 0.9723796508030207, "sharpe_excess": 0.8830750425581356, "max_drawdown": -0.09055134535789788, "total_return": 0.5612851312526534, "turnover": 1.2996836207016111, "n_trades": 1200}
BENCHMARK_IS: {"cagr": 0.05783520753495619, "ann_vol": 0.07437011683280416, "sharpe": 0.7932767507601091, "sharpe_excess": 0.736005261635088, "max_drawdown": -0.12594836388636033, "total_return": 0.7530430699717834, "turnover": 0.3888660488255888, "n_trades": 1200}
OOS: {"cagr": 0.008475886913922093, "ann_vol": 0.07089264157080037, "sharpe": 0.15452163198033314, "sharpe_excess": -0.2143504360807379, "max_drawdown": -0.18355819673717277, "total_return": 0.05180426668333382, "turnover": 1.4086531543690537, "n_trades": 720}
BENCHMARK_OOS: {"cagr": 0.0632801381856638, "ann_vol": 0.1034979077842937, "sharpe": 0.6448170516493645, "sharpe_excess": 0.39204525529237244, "max_drawdown": -0.19912741722138194, "total_return": 0.443654368062264, "turnover": 0.29054547573304795, "n_trades": 720}
FULL: {"cagr": 0.03155013098413706, "ann_vol": 0.05715359335058915, "sharpe": 0.5721232877921661, "sharpe_excess": 0.35477438273820266, "max_drawdown": -0.18355819673717233, "total_return": 0.6421663625607941, "turnover": 1.3405201159229092, "n_trades": 1920}
BENCHMARK_FULL: {"cagr": 0.05987242907263779, "ann_vol": 0.08643113425149468, "sharpe": 0.7161433851174192, "sharpe_excess": 0.5720709289917763, "max_drawdown": -0.19912741722137983, "total_return": 1.5307882853660648, "turnover": 0.35202026745790704, "n_trades": 1920}
```

## 主要问题

1. **中｜固定资产池存在幸存者和事后选样风险。** 十只基金固定于配置，取数要求各基金在纳入的所有日期有有效报价。缺失或退市会中止，无法在历史中保留退出标的并结算持仓。README 已披露固定存续名单的局限。同池等权基准也承担这项偏差。`config.yaml:2–3`、`strategy.py:33–43`、`strategy.py:254–256`、`strategy.py:304–310`、`README.md:25–26`。
2. **中｜样本外收益弱，尾部风险目标缺少直接结果。** 样本外年化复合收益约 0.85%，同池等权约 6.33%。策略相对 BIL 的超额夏普为负，年化波动和最大回撤幅度均低于等权。指标未报告策略和基准的样本外实现 CVaR，无法据此比较两者最差日收益的平均损失。`strategy.py:214–230`、`codex_rerun_logs/rerun_20261127_184655.log:15–16`。
3. **中｜开盘成交及分配复投是简化假设。** 同一日线开盘价用于算量和模拟成交。每笔买卖按金额合计扣 2 bps 手续费和 3 bps 滑点，披露与代码一致。固定扣减没有反映不同标的的开盘深度、价差变化及市场冲击。除息日调整立即计入旧仓价值，分配实际到账及其间的资金占用未建模。`strategy.py:95–101`、`strategy.py:171–191`、`strategy.py:262–267`、`README.md:27–28`、`README.md:41`。
4. **低｜缓存命中时缺少日期覆盖检查。** 首末日期核对仅在下载分支执行，文件名正确但覆盖不全的缓存可能通过读取检查。两条路径都未用交易所日历发现全市场整行缺失。本次副本缓存的首末日期与配置一致，现有报价行的各标的开收盘价均为有限正值，分配列均为有限非负值。`strategy.py:33–43`、`strategy.py:46–57`、`strategy.py:78–82`、`config.yaml:5–8`。
5. **低｜机器输出的策略标识多一个空格。** `config.yaml:1` 使用 `629_ non_asymptotic_analysis_of_sgld_with_dis`，原样进入 `RESULTS_JSON`，与目录和报告标题的标识不同。此处只发现标识不一致。`strategy.py:315–328`、`backtest_results.md:1`、`codex_rerun_logs/rerun_20261127_184655.log:19`。

## 数据与滞后

- 行情只使用 Yahoo Finance 的免费公开日线及分配事件，通过 `yfinance` 读取，运行路径优先读取本地缓存。副本缓存的抓取时间与日志一致。下载参数为 `auto_adjust=False, actions=True`，使用拆分调整口径的 `Open`、`Close` 和同日分配，BIL 只供报告计算超额夏普。代码无 CRSP、WRDS、PERMNO 数据依赖，无加密货币拉取、付费接口、券商接口或实盘下单路径。`config.yaml:2–3`、`strategy.py:46–77`、`strategy.py:254–276`、`strategy.py:281–288`、`strategy.py:309–326`。[yfinance 日线接口](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html) · [Yahoo 价格调整说明](https://help.yahoo.com/kb/SLN28256.html)
- 月末收盘发出信号，默认下一交易日开盘模拟成交。按成交日期分段，样本内为 2010-01-04 至 2019-12-31，样本外为 2020-01-02 至 2025-12-31。正式路径连续持仓，样本外每次只用当时已结束的滚动窗口，可包含早期样本外数据。敏感性计算切至样本内结束日，无按结果选择正式配置的代码。README 所称参数在查看结果前固定，缺少带时间戳的锁定证据。论文晚于回测区间公开，样本外是历史时间切分。`config.yaml:4–22`、`strategy.py:137–167`、`strategy.py:281–314`、`README.md:26`、`README.md:35`。[论文发表记录](https://arxiv.org/abs/2611.00578)
- 源文对照中，Softmax、VaR 阈值、正部尾部梯度、对阈值及参数的 L2 正则和高斯扰动均与论文式（6–9）相符。第 4.3 节的置信度、正则、逆温度和步长与配置一致。历史窗口、批量抽样、末段平均及月度换仓是 README 披露的实现选择。PyPortfolioOpt 的松弛变量目标与 TensorFlow Probability 的预条件 SGLD 均为方法参照。`strategy.py:104–134`、`strategy.py:143–164`、`config.yaml:9–18`、`README.md:7–21`。[论文第 2、4 节](https://arxiv.org/html/2611.00578v1) · [PyPortfolioOpt 源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py) · [TensorFlow Probability 源码](https://github.com/tensorflow/probability/blob/main/tensorflow_probability/python/optimizer/sgld.py)

## 第二遍：滞后与幸存者偏差

- **执行路径。** 假设成交日为 `t`。月界只用日期索引确定，正整数滞后将目标放到信号日之后。损失切片止于上一月末收盘，抽样与种子只依赖该窗口、配置和信号日，未用前瞻标签、跨样本归一化或成交日收盘。报价缺值报错，未前填、后填或插值。开盘先重估旧仓、再调仓，收盘才计盘中损益。本遍未发现同日收盘信号同价成交。`strategy.py:33–43`、`strategy.py:69–79`、`strategy.py:95–101`、`strategy.py:137–167`、`strategy.py:196–211`、`strategy.py:237–239`。
- **发布时间。** 无财报、宏观或指数公告数据进入信号。现金分配按除息日入账，未回灌至更早日期。若成交日恰逢除息，旧仓开盘价值依赖该日分配额，隐含金额在开盘前已知。数据仅保存事件日和整批抓取时刻，未按逐笔公告时刻核验历史可得性；资本利得分配缺值按零处理。README 所引 iShares 时间表覆盖 2026–2028，可说明其公告惯例，对本样本各基金历史公告时点的证据有限。`strategy.py:51–56`、`strategy.py:69–79`、`strategy.py:95–101`、`strategy.py:203–206`、`README.md:34`。[iShares 分配时间表](https://www.ishares.com/us/literature/shareholder-letters/isharesandblackrocketfsdistributionschedule.pdf)
- **资产池时点。** 发行方资料显示十只基金和 BIL 均在预热开始前成立，副本缓存从预热首日即有全部标的报价。代码直接持有基金份额，没有以事后公布的指数成分重构历史，也未用成立前价格。实时可执行的是既定名单的月度再平衡。资料未提供起始时已经锁定该名单的记录，完整历史要求也没有处理样本中退市或中途新设的候选基金。`config.yaml:2–8`、`strategy.py:33–43`、`strategy.py:69–82`、`strategy.py:254–276`、`README.md:26`。[iShares](https://www.ishares.com/us/literature/brochure/ishares-product-list-en-us.pdf) · [SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [GLD](https://www.spdrgoldshares.com/usa/gld/) · [BIL](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil) · [VNQ](https://fund-docs.vanguard.com/F0986.pdf) · [DBC](https://www.invesco.com/us-rest/contentdetail?contentId=85a4ee3b-8b05-4588-bd44-81949aab2ff4&dnsName=us)

## 成交数量检查

**PASS。** 成交日 `t` 的旧仓开盘市值等于昨收仓值乘以 `Open[t] / (Close[t-1] - Distribution[t])`，与现金合计构成调仓预算。代码用开盘市值、已滞后权重和费率求扣费后的目标市值，成交份额按 `(目标市值 - 旧仓开盘市值) / Open[t]` 计算，成交金额再乘同日开盘价。成交及剩余现金计算完成后，才用 `Close[t] / Open[t]` 计算盘中损益。因此数量、金额和目标仓值均不依赖成交日收盘或更晚的价格。`strategy.py:95–101`、`strategy.py:171–191`、`strategy.py:196–210`、`strategy.py:270–276`。

## 参数敏感性

- 正式配置的关键参数包括 252 日窗口、95% CVaR 置信度、正则 `5e-5`、逆温度 `1e7`、步长 `5e-4`、每批 8 个联合情景、60,000 次迭代、末 10,000 次权重平均、种子 629 与损失尺度 100。执行还依赖固定资产池、月度调仓、1 个交易日滞后及合计每边 5 bps 摩擦。`config.yaml:2–26`、`strategy.py:27–30`、`strategy.py:104–134`、`strategy.py:137–167`。
- 复用日志的样本内测试共 6 套，含正式配置。将窗口改为 231 或 273 日、置信度改为 94% 或 96%、或将摩擦倍增至 10 bps 后，五组年化复合收益约为 4.49% 至 4.58%，夏普约为 0.958 至 0.971。正式样本内约为 4.56% 和 0.972。局部单因素变化对这些样本内指标影响有限。近一年窗口的有效尾部观测少，极端日可改变解。官方日志未覆盖优化器参数、种子、资产池、执行滞后或因素组合的敏感性，样本外也只有正式参数的结果。本会话未做新探针，也未以样本外结果选参。`strategy.py:281–305`、`codex_rerun_logs/rerun_20261127_184655.log:3–9`、`codex_rerun_logs/rerun_20261127_184655.log:13–16`。

## 建议

- 保留当前正式结果。后续记录带时间戳的配置与资产池，依据当时可得的上市和流动性信息定名单，并明确停牌、退市和清算处理。补充逐笔分配公告日期和到账假设。
- 为两种取数路径统一日期覆盖校验，统一配置与报告的策略标识。若继续评估尾部风险目标，在样本内预先固定测量口径，再报告策略及同池基准扣费后的样本外实现 CVaR。

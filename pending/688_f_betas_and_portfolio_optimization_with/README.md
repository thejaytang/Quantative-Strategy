# 688_ f_betas_and_portfolio_optimization_with

策略用平方 Hellinger 距离来估计标普 500 行业 ETF 的下行暴露。它分别对市场单日损失和从市场前高到当日的回撤加压，再以仅做多、带权重上限的组合压低两类暴露中较高的一项。研究问题是，这种配置在承担行业集中和换手成本后，能否降低相对 SPY 的下行风险。

## 论文与实现

Rui Ding（2023），[f-Betas and Portfolio Optimization with f-Divergence induced Risk Measures](https://arxiv.org/abs/2302.00452)。期刊勘误补充了散度风险度量的早期研究引文。[期刊版本](https://doi.org/10.1080/14697688.2023.2230629) · [勘误](https://doi.org/10.1080/14697688.2023.2239659)

论文用 Yahoo Finance 的标普 500 指数和道指成分股做数值实验。它比较了 2006-01-01 至 2013-06-28 和 2013-07-01 至 2021-01-01 两个不重叠区间的风险暴露，并在 2006、2013 和 2022 年的个案中观察不同压力半径下的变化。论文展示的是风险度量与排序的行为，月度配置规则和含摩擦的策略回测是这里新增的研究设定。作者指出，压力半径过大时，权重可能集中于极少数极端观测，回撤贝塔对半径的敏感程度也随市场阶段变化。[论文第 5–8 节](https://arxiv.org/pdf/2302.00452)

每月首个交易日收盘后，取截至当日的 252 个日收益观测。按论文式（19）、（24）和（25），以均匀经验分布 `p` 为中心，求使 `q · 市场损失` 最大的概率 `q`，约束 `sum(q) = 1`、`q ≥ 0` 和 `1 − sum(sqrt(p*q)) ≤ δ`。默认半径 `δ = 0.20` 来自论文的跨期实验。单日情景的损失为窗口均值减当日日收益。回撤情景采用式（26）至（29）的同一市场前高逻辑，路径为未复利累计收益，每个窗口从零起算。ETF 的区间损失从最近一次市场前高日收盘起计算，区间包含当日、排除前高日收益。这个端点约定使市场自身的回撤贝塔为 1，与预印本式（28）字面上包含前高日的写法有别。[论文第 5 与第 7 节](https://arxiv.org/pdf/2302.00452)

两类情景各求一次最坏分布，用同一组市场情景概率对各 ETF 的损失加权，再除以对应的市场加权损失。以这两组贝塔为线性暴露，用 SciPy 线性规划最小化组合两类贝塔中的较大者。权重总和为 1，每只 ETF 的目标权重上限为 25%。遇到市场分母接近零时忽略对应风险项。两项同时失效时采用等权。实现范围限于单条历史路径上的有限经验分布和上述配置问题，CAPM 均衡、连续测度、多路径模型及论文的期望收益约束属于原论文的理论范围。SPY 作为市场代理，其最优性属于实证假设。

## 开源同类实现

- 原论文的公开实现 `none found`。检索了作者与论文编号，以及 GitHub、复现包、QuantConnect、Quantopian 与 PyPI，使用的关键词包括 `Rui Ding 2302.00452 Hellinger-Beta implementation`、`Hellinger-Drawdown Beta replication notebook`、`distributionally robust portfolio Hellinger Python` 和 `drawdown beta portfolio optimization tutorial`。
- 阅读了 skfolio 的 `DistributionallyRobustCVaR` 源码与文档。它用历史情景、Wasserstein 球和 CVaR 写成带权重约束的有限凸优化。这里参考了将情景风险和权重约束明确写进优化问题的做法，求解的是平方 Hellinger 球内的市场情景概率，再将两组市场贝塔用于线性规划。许可证为 BSD-3-Clause，策略代码独立编写。[GitHub 源码](https://github.com/skfolio/skfolio/blob/main/src/skfolio/optimization/convex/_distributionally_robust.py) · [API 文档](https://skfolio.org/generated/skfolio.optimization.DistributionallyRobustCVaR.html) · [PyPI](https://pypi.org/project/skfolio/) · [许可证](https://github.com/skfolio/skfolio/blob/main/LICENSE)
- 阅读了 QuantConnect 的滚动优化教程。参考其月度调度与历史窗口预热的设计。教程随窗口重选 EMA 参数，本策略固定超参数，每月只重估压力暴露，并单独模拟下一交易日的开盘成交。示例代码仅供阅读。[QuantConnect 教程](https://www.quantconnect.com/docs/v2/writing-algorithms/optimization/walk-forward-optimization)
- 检索到 `ipo-lab/drrp_w` 的 Wasserstein 风险平价复现。其滚动批次设计和端到端学习用于估计不确定集合，和论文固定 Hellinger 半径下的市场贝塔是不同问题。仓库首页未列出许可证，代码仅供阅读。[DRRP-W 复现仓库](https://github.com/ipo-lab/drrp_w)

## 数据与模拟

- 资产池为 1998 年推出的九只 Select Sector SPDR ETF（XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY）。这一固定、样本开始前已存在的基金组代替论文的道指个股和候选条目的标普个股池，避免用当前个股名单重建过去。行业基金仍有基金存续与产品家族选择偏差，且缺少后来独立推出的房地产和通信服务基金。行业分类调整会改变同一代码的实际暴露。[基金报告](https://www.sec.gov/Archives/edgar/data/1064641/000095012315006787/b30379a1nvcsrs.htm)
- 开盘价、收盘价、拆股记录、分红及资本利得分配仅来自 yfinance 公共日线。使用 `auto_adjust=False`、`repair=False`。Yahoo 的开收盘价与分配金额已统一到拆股调整单位，模拟直接在这种单位下持有和成交。信号和 BIL 收益为 `(当日收盘价 + 当日每单位现金分配) / 上一日收盘价 − 1`。现金分配单独计入组合。XLF 在 2016 年的 XLRE 实物分配由 Yahoo 以 1.231 倍拆股形式表达，模型沿用这一口径，将该分配的价值留在 XLF 价格序列中。[Yahoo Finance](https://finance.yahoo.com/) · [发行人实物分配文件](https://www.ssga.com/library-content/products/fund-docs/etfs/us/tax-documents/US-Form-8937-XLF-Signed-New.pdf)
- 数据请求始于 2006-07-01，预热数据只供滚动窗口使用。评估区间为 2008-01-02 至 2025-12-31，样本内截至 2023-07-31，样本外自 2023-08-01 起。样本外开始时间晚于论文和勘误发布，分界处延续已有头寸和滚动窗口。首次下载后将日线、公司行动和 UTC 抓取时间缓存到 `data_cache/`，重复运行使用同一份快照。
- 信号在月初首个交易日收盘后形成，默认滞后 1 个交易日，在下一交易日开盘按当时价格计算数量并模拟成交。每笔买卖按开盘名义金额分别扣 2 bps 成本和 3 bps 滑点。现金预算同时涵盖两项摩擦，允许碎股，闲置现金按零收益。只有除息前已持有的份额产生应收分配款，除息日计入组合价值，60 个日历日后首个交易日计入可用现金。由于数据不提供历史实际付款日，这个延迟是保守的结算假设。
- SPY 基准在评估首日开盘以相同摩擦买入并持有，现金分配入账后留存。超额夏普用每日组合收益减 BIL 日总收益，再除以每日超额收益的标准差并按 252 日年化。普通夏普以零收益为参照。换手率为每日买卖名义金额合计除以开盘组合价值，再按 252 日年化。成交笔数按标的与执行日计数，买卖均计入。

## 稳健性与前视自查

`PARAM_COMBOS_TRIED: 6` 包括一组正式配置和五组样本内变体。逐项检查半径 0.15、0.25 和窗口 210、294 个交易日，并将成本与滑点同时翻倍做一次压力测试。变体回测止于样本内结束日。正式配置保留论文半径和预先设定的窗口、权重上限与执行参数。

- **信号滞后**。每个信号窗口只到决策日收盘。成交日开盘用于估值、定量、计算成本和模拟成交。成交日收盘只用于日末估值或产生之后才执行的信号。
- **数据可用时间**。信号使用已结束的日线以及当日生效的公司行动。分配款先确认为应收款，延迟后进入买入预算。BIL 只在日度绩效归因中使用。策略没有需要估计发布日期的宏观或财报变量。
- **拆股与复权**。同一标的始终以一致的拆股调整单位计算开盘成交和现金分配。报价、每单位分配及数量在同一尺度下换算，后续拆股导致的统一缩放在收益率和成交名义金额中抵消。策略未使用成交日收盘价生成开盘调整因子。
- **样本切分**。敏感性计算输入先截断至样本内。正式规格固定后逐月推进，样本外的滚动计算可使用执行时已经发生的数据，全样本指标只作汇总。

自查中改变成交日收盘价后，成交数量、费用和现金保持一致。按标的统一缩放报价与分配后，信号权重、组合收益和成交笔数一致。单独截取样本内重跑，目标权重和每日结果与全期运行的样本内部分一致。

风险包括压力概率集中于少数历史情景、行业暴露漂移、低市场暴露在上涨阶段落后、短样本外期间、开盘滑点的变化及历史数据修订。样本外区间是回顾性的历史留出评估。固定费率和碎股假设简化了开盘流动性和市场冲击。两类贝塔衡量历史压力下的相对暴露，实际回撤仍取决于未来市场路径。

## 运行

已回测。运行输出见 [official_run.log](logs/official_run.log)，末行为 `RESULTS_JSON`。在本目录执行以下命令可复现正式样本内、样本外、全期与 SPY 基准指标。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

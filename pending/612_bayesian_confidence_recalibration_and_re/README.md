# 612 贝叶斯置信集重标定与行业 ETF 鲁棒配置

已回测，待 Gatekeeper 审阅。仅供研究。

## 论文与策略思路

Han Yanç（2026），*Bayesian Confidence Recalibration and Research-Equilibrium Criticality: Temporal Support in Robust Portfolios*。[arXiv:2609.03741](https://arxiv.org/abs/2609.03741)

原论文第 2 节和电子附录 B 给出高斯先验逐个更新时的自然坐标不变性。相同似然保持早期置信集的自然坐标偏移，新构造的等置信水平集合则会改变该偏移的边界。第 3 节以单一风险资产、已知波动率、连续时间高斯学习和 CARA 效用研究最坏情形选择及置信集替换的福利代价。第 4–5 节进一步引入研究供给、验证和发布时点，临界性结论依赖光滑均衡、固定活跃约束区间和可达性等条件。论文包含解析示例和理论图示，无市场数据样本、交易频率或可直接采用的回测参数。[论文全文及电子附录](https://arxiv.org/pdf/2609.03741)

策略将第 2 节的置信集更新和第 3 节的一期鲁棒选择应用于九只美国标普行业 ETF。每年 1 月和 7 月调仓前，以截至信号日的最近 252 个交易日相对 BIL 收益估计似然协方差，向对角矩阵收缩 20%，并在本期内固定协方差。用该窗口之前独立的 63 个交易日的跨行业平均超额收益作共同先验均值，先验精度相当于 63 次观测。随后每月将新增的已完成日收益递推更新至高斯后验。

对白化后的漂移使用自然参数矩形，设后验精度为 (nI)。默认重标定的自然参数半宽为 (z\sqrt{n})，映射到白化漂移空间的半宽为 (z/\sqrt{n})。继承置信集的替代规格将自然参数半宽固定在期初值 (z\sqrt{n_0})，此后漂移半宽为 (z\sqrt{n_0}/n)。默认 (z=0.67448975)，对应各白化坐标的约 50% 边际区间。区间精度有赖于高斯假设与协方差估计。

按年化一期均值方差确定性等价选择最坏漂移下的权重，风险厌恶系数为 4。将收益协方差约束为固定估计值的 90%–110% 倍，方差项取上限。用 SciPy 求解带上一收盘实际权重偏离的二次惩罚（系数 0.025）。只做多，每只行业 ETF 的调仓目标上限为 25%，剩余权重配置 BIL。本实现保留两种置信集更新规则，采用离散时间和固定期内协方差，省略连续时间对冲项、动态 Bregman 福利度量以及内生研究、因果网络和验证时滞模型。

## 开源同类实现

论文专属代码查找结果为 `none found`。查阅 arXiv 论文与电子附录，并用 `2609.03741 GitHub code replication`、`"Research-Equilibrium Criticality" Han Yanç replication package`、`Bayesian Confidence Recalibration Quantopian QuantConnect`、`robust portfolio box uncertainty mean covariance Python PyPI` 和 `Black Litterman portfolio optimization Bayesian research notebook ETF` 检索。

- **Riskfolio-Lib（BSD-3-Clause）**。阅读 `wc_optimization` 中的矩形均值最坏项与协方差半正定约束。这里在白化空间计算矩形的支撑函数，协方差集合使用比例区间，并用 SciPy 求解带调仓惩罚的二次目标。[源码](https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py) · [文档](https://portfoliooptimization.org/riskfoliolib/portfolio.html) · [PyPI](https://pypi.org/project/riskfolio-lib/) · [许可证](https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt)
- **PyPortfolioOpt（MIT）**。阅读 `bl_returns` 与 `bl_cov`，参考先验、观测及其精度共同决定后验的做法。这里用历史行业收益递推，并显式记录每期自然参数矩形的起始边界。[源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/black_litterman.py) · [PyPI](https://pypi.org/project/pyportfolioopt/) · [许可证](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE)
- **Palomar 第 14 章教程**。参考矩形半宽对配置集中度的影响，以及将单期配置函数应用于向前滚动回测的方法。这里使用行业 ETF、贝叶斯漂移与次日开盘成交。[教程](https://portfoliooptimizationbook.com/python-code/python-robust-portfolios.html)
- **QuantConnect LEAN 文档与研究笔记**。查阅 Black–Litterman 配置接口，参考 Sortino 笔记仅用历史窗口逐月生成权重的方法。这里直接使用公开 ETF 日线和鲁棒确定性等价目标，用独立的开盘模拟器计入成本和滑点。[文档](https://www.quantconnect.com/docs/v2/writing-algorithms/algorithm-framework/portfolio-construction/supported-models) · [研究笔记](https://www.quantconnect.com/research/15928/sortino-portfolio-optimization-with-alpha-streams-algorithms/)

以上材料仅参考方法。代码独立编写，回测由本目录脚本运行。

## 数据、样本与成交

- 数据来自 Yahoo Finance，使用 yfinance 公共日线，缓存至 `data_cache/`。行业 ETF 为 XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY。BIL 同时作为防御仓位和超额夏普参考，SPY 为买入并持有基准。[yfinance 下载接口](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 预热自 2009-01-02 起。样本内为 2011-01-03 至 2019-12-31，样本外为 2020-01-02 至 2026-10-30。样本外承接样本内最后状态。论文发表于 2026 年，因此样本外属于按时间划分的历史试验。
- 每月首个交易日开盘调仓。默认用前一交易日收盘后的信息生成目标权重，配置项 `signal_lag_sessions` 默认 1。成交金额由开盘时点的市值、目标权重和费用共同确定。每次买卖金额均计入 2 个基点成本与 3 个基点滑点，包含 BIL 和 SPY 的成交。预留交易费用并保持现金非负。SPY 在回测首日开盘买入，持有至末日收盘。
- `auto_adjust=True` 对开盘和收盘采用一致的拆分及分红复权口径。模拟按复权价格比值计量头寸，允许分数份额；分红隐含按复权总回报处理。首日策略、SPY 与用于计算超额夏普的 BIL 参考收益均从开盘起计量，此后使用收盘到收盘的日收益。
- 波动率、夏普和换手率按每年 252 个交易日折算。换手率以每次调仓的买卖金额之和除以成交前开盘市值后年化。`n_trades` 为有实际金额变化的单标的成交次数。各期回撤从该段起点计算。

## 稳健性与前视自查

`PARAM_COMBOS_TRIED: 5`。默认规格固定后，独立在样本内测试 (z=0.50\) 和 (z=0.85\)、继承置信集、成本与滑点同时翻倍。四组结果由 `ROBUSTNESS` 输出，正式 `RESULTS_JSON` 来自默认规格。

- **信号与成交滞后**。调仓前收盘更新模型，下一交易日开盘先给旧头寸估值，再求扣费后的目标金额，收盘仅用于成交后估值与后续信号。将测试成交日全部收盘价上调 50%，已发信号和该日开盘成交量保持一致。逐笔核对现金非负及交易前后的资金与成本恒等式。
- **数据发布时间**。策略输入仅为已结束交易日的行业 ETF 与 BIL 收盘收益。BIL 也适用相同的时点规则。开盘仅使用已确定的目标权重和当时的开盘报价。
- **拆分与调整**。权重、收益和开盘成交金额基于同一复权序列的价格比值，后续公司行动造成的统一历史缩放会在比值中抵消。对各 ETF 分别缩放整条序列，收益与换手率在求解容差内一致。以 2025-12-05 XLE 拆分为例检查复权行情。[State Street 拆分公告](https://investors.statestreet.com/investor-news-events/press-releases/news-details/2025/State-Street-Investment-Management-Announces-Share-Splits-for-Five-Select-Sector-SPDR-ETFs/default.aspx)
- **样本内外分离**。用截断至样本内末日的数据重跑默认规格，逐日结果与全期运行的样本内前缀一致。样本外的协方差刷新和后验更新只使用当时已知的历史，未用样本外结果选择参数。

## 风险与复现

固定九只早期上市且延续至今的 ETF，存在基金存续与行业覆盖偏差；未复原所有历史可选基金及其成分。回看收益可能预测失效，高斯分布和固定期内风险假设可能低估相关性突变与尾部风险。Yahoo Finance 历史行情可能修订，BIL 仍有短期利率和流动性风险。开盘成交模型忽略开盘深度、冲击成本、最低费用和税收，分红复权不模拟实际到账日期。

在本目录运行以下命令。首次运行下载公共数据，后续运行复用原抓取时间和缓存数据。最后一行是 `RESULTS_JSON`。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

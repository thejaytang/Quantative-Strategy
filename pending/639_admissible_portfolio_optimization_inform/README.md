# 639 Admissible Portfolio Optimization

研究回测，待审。

## 论文与策略思路

*Admissible Portfolio Optimization: Information Constraints, Conditional Efficient Frontiers and the Price of Causal Identification*，Alejandro Rodriguez Dominguez，2026。[arXiv 摘要](https://arxiv.org/abs/2610.00147) · [v2 全文](https://arxiv.org/html/2610.00147v2)

论文把信息筛选放在权重优化之前。美国股票主样本覆盖 2010–2024 年，有 147 只具有完整历史的股票和 180 个候选驱动变量。论文在分离的窗口内，用最大绝对残差相关筛选驱动变量，另行估计协方差并评估最小方差组合。它也检验了预先分散的行业组合，讨论仍有共性风险时将残差协方差对角化会如何影响风险估计。市场实验的同日回归用于分解历史风险，驱动变量滞后后解释力明显减弱。参见论文第 4.2 至 4.7 节及附录 D。[原论文](https://arxiv.org/html/2610.00147v2)

本策略将两阶段流程移到美股行业 ETF。每月使用 240 个交易日的筛选窗，在 SPY、HYG、TLT、GLD、UUP 和 VIX 的历史同日收益变化中逐步加入最多三个驱动变量。筛选依据是行业收益回归后的最大绝对残差相关，每一步只接受能降低该统计量的候选。达到 0.30 即停止，超出容差时使用贪心路径中残差相关最低的集合，并在输出报告容差通过比例。相隔 5 个交易日的独立估计窗用最近 120 个交易日估计暴露及完整的非对角残差协方差。

收益预测是本策略的扩展。用前一收盘时已知的期限利差和 SPY 的 20 日波动率拟合驱动变量的下一交易日收益，采用岭回归。用 30 日半衰期估计驱动变量预测误差协方差，再通过暴露映射至行业并加上完整残差协方差。对行业预期收益的横截面差异保留 25%，以风险厌恶系数 5 求解均值方差目标。组合仅做多，目标权重合计为 100%，单只基金目标权重上限为 35%。使用固定相关容差和最小缺陷诊断，复现范围限于统计筛选与风险估计。因果识别、无套利滤过检验、跨制度不变性、重选迟滞与论文的置信界校准均在复现范围之外。

## 开源同类实现

- 论文专用复现包：none found。以论文全名、`2610.00147 GitHub replication code`、作者名加 `admissible portfolio optimization screening off information repository` 检索 arXiv、GitHub 和公开索引。论文附录提及它的实验脚本，可下载的 arXiv 源包包含论文 TeX 与构建元数据。策略按正文和附录独立实现。[arXiv v2 源包](https://arxiv.org/src/2610.00147v2)
- PyPortfolioOpt（MIT）。阅读 `max_quadratic_utility`，借鉴在有界权重和预算约束下求二次效用最优解的接口结构。这里通过 SciPy 独立求解，由滚动筛选和条件回归提供矩估计。[GitHub](https://github.com/PyPortfolio/PyPortfolioOpt) · [求解器代码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- Cvxportfolio（GPL-3.0-or-later）。阅读 ETF 月度示例，借鉴逐期估计与费用入模的设计。示例对多期规划的参数网格按回测绩效排名。这里采用固定的单期目标、每月开盘成交和仅样本内的敏感性分析，独立编写模拟器。[GitHub](https://github.com/cvxgrp/cvxportfolio) · [ETF 示例](https://github.com/cvxgrp/cvxportfolio/blob/master/examples/etfs.py) · [PyPI](https://pypi.org/project/cvxportfolio/)
- Quantopian 因子风险教学 notebook 与 QuantConnect 条件优化示例作为相关教程。前者的共同因子暴露用于组合约束，后者经 PredictNow 服务提供条件优化权重。这里由公开行情和利差直接估计风险与权重。以上参考实现均只借鉴思路，策略代码独立编写。[Quantopian notebook](https://notebook.community/quantopian/research_public/notebooks/lectures/Factor_Based_Risk_Management/notebook) · [QuantConnect 示例](https://github.com/QuantConnect/HandsOnAITradingBook/blob/master/08%20AI%20for%20Risk%20Management%20and%20Optimization/01%20Conditional%20Portfolio%20Optimization%20Applied/main.py)

## 数据、区间与执行

- 行情来自 yfinance。投资范围固定为历史上最早成立的九只 Select Sector SPDR 行业基金。市场驱动变量和计算超额夏普的 BIL 也取自 Yahoo Finance。基准每月在同一开盘时点对同一篮子等权再平衡，采用同样的成本。[基金发行方资料](https://www.sectorspdrs.com/api/documents/by-fullname/General%20Documents/2025%20Investing%20With%20Sector%20SPDRs)
- 宏观输入为 FRED 日频 10 年期减 2 年期美债利差 T10Y2Y。每月固定使用月初至少早 14 个日历日、至多早 35 日的最新有效观测。逐月与上月末的 ALFRED 公开存档比较了所选观测日期及数值。回测从 FRED CSV 读取数据，并用配置中的 SHA-256 摘要检查锚点。调整宏观序列、选值规则或扩展审查日期，需要重做存档比较并更新摘要。[FRED CSV](https://fred.stlouisfed.org/graph/fredgraph.csv?id=T10Y2Y) · [ALFRED 存档说明](https://alfred.stlouisfed.org/help/downloaddata)
- 2015 年起预热。样本内为 2017-01-03 至 2020-12-31，样本外为 2021-01-04 至 2025-12-31。样本外保持原有参数，逐月只用当时已结束的窗口更新估计。组合跨越样本边界时连续持有，按日切分回报。
- 信号在月度首个交易日的上一交易日收盘后确定权重，月度首个交易日开盘按当时价格和可用资金模拟成交。手续费 5 bps，滑点 5 bps，买卖均按成交金额扣除。先在开盘资金预算中计入费用，再计算可承担的目标份额。支持分数份额，现金不得为负。成交笔数按高于开盘价值的 $10^{-8}$ 的单项资产调整计数，换手按买卖金额之和除以开盘价值并年化。
- yfinance `auto_adjust=True` 的拆分与分配复权开盘价、收盘价用于总回报模拟。信号使用相对价格，模拟用相同口径的复权单位计量份额。数据缓存位于 `./data_cache/`，输出包含各源抓取时间。夏普使用日收益，超额夏普使用与 BIL 对齐的日收益差，二者均按 252 个交易日年化。

## 前视自查

1. 信号滞后。筛选、估计与状态输入的截止点均在成交之前。成交数量使用开盘数据，成交日收盘价只用于当日估值及后续信号。
2. 数据可用性。期限利差应用月初时点的发布缓冲，并逐月校对当时的历史存档。预测回归把前一收盘的状态与下一交易日收益配对。
3. 拆分与分配。统一使用复权相对价格和同口径份额。未来事件带来的历史价格共同缩放会在价格比率和份额换算中抵消。
4. 样本划分。每次信号的筛选和估计取不重叠的过去子窗，最终评估始终在信号之后。脚本对照截断输入与完整输入的样本内结果，并限定替代参数只在样本内运行。

## 稳健性与风险

`PARAM_COMBOS_TRIED: 5`。包括默认规格、100 日与 140 日估计窗、仅保留残差协方差对角线、以及手续费和滑点各加倍。四个替代规格仅在样本内比较，等权基准另算。默认参数沿用预设的 120 日估计窗。

行业基金已经在基金内部做过分散，筛选后仍可能有明显的共同残差风险。短窗收益预测、宏观状态的月度冻结和风险关系变化都可能降低稳定性。行业权重限制约束单只基金在调仓时的权重，相关行业仍可能集体回撤。固定的老基金系列减少成员回填，仍有产品系列存续与行业重分类偏差。模拟使用固定滑点，实际开盘流动性、冲击成本和分数份额实现会因条件而异。

## 复现

在本目录运行以下命令。末行 `RESULTS_JSON` 始终对应默认配置及其等权基准。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

# 844_optimal_portfolio_execution_in_a_regime

研究状态：已回测，待审。

## 策略思路与论文

先用行业动量和市场状态条件协方差设定月度目标权重，再在接下来的交易日逐步执行。执行模型在两种代价之间取舍。一方面，越早接近目标，承担的组合跟踪风险越小。另一方面，单笔金额越大，在流动性较弱的 ETF 上产生的冲击越高。基准使用同一目标、期数和成本，在每次决策时按剩余期数等分剩余调整量。

Xiaoyue Li, John M. Mulvey（2023），*Optimal Portfolio Execution in a Regime-switching Market with Non-linear Impact Costs: Combining Dynamic Program and Neural Network*。论文许可为 CC BY-NC-SA 4.0，仅参照方法。[arXiv 原文](https://arxiv.org/abs/2306.08809) · [PDF](https://arxiv.org/pdf/2306.08809)

论文第 2–5 节给定可观测的马尔可夫状态，并允许暂时与永久冲击随状态和跨资产交易量变化。作者先将原组合近似分解为正交组合，各自用贝尔曼递推求解清仓，再用这些轨迹预训练单隐层网络，最后在原组合模型上优化 CRRA 或均值–方差目标。十资产示例随机生成收益分布、协方差和冲击矩阵，模拟一万条十期路径。论文没有给出真实交易样本或样本外历史回测。第 6 节指出单资产动态规划是计算瓶颈，长周期可合并预训练步骤，但过度合并会削弱初始解。第 7 节把缓慢衰减的暂时冲击列为后续方向。

这里保留状态转移、组合协方差、非线性成交冲击和多期执行的权衡。目标从单次卖出清仓改为反复双向调仓。执行直接求解带约束的凸二次规划，保留跨资产跟踪风险，暂时冲击只建模自身成交，历史价格路径视为外生。

## 开源同类实现

原论文公开代码和逐项复现包搜索结果为 `none found`。检索覆盖论文 arXiv 页面、GitHub、教程、QuantConnect / Quantopian 风格笔记本和 PyPI，使用的词组包括 `2306.08809 GitHub code replication PyPI`、`Xiaoyue Li John Mulvey optimal portfolio execution code`、`regime switching nonlinear optimal execution QuantConnect Quantopian notebook` 和 `optimal execution Almgren Chriss cvxportfolio PyPI`。以下两项仅借鉴方法，代码独立编写。

- **Cvxportfolio（GPL-3.0-or-later）**。阅读 `MultiPeriodOptimization` 和 `TransactionCost`。参考滚动规划只执行第一步、用滞后成交额和波动率估算冲击的方法。这里采用按市场状态混合的协方差、用前收盘价与日内高低差构造的波幅、二次成交冲击，以及下一交易日开盘模拟。[GitHub](https://github.com/cvxgrp/cvxportfolio) · [策略源码](https://github.com/cvxgrp/cvxportfolio/blob/master/cvxportfolio/policies.py) · [成本源码](https://github.com/cvxgrp/cvxportfolio/blob/master/cvxportfolio/costs.py) · [PyPI](https://pypi.org/project/cvxportfolio/)
- **Sparsh Gautam 的多资产 Almgren–Chriss 示例（未找到明确许可）**。阅读 `optimal_trajectory` 和 `cost_and_variance`，参考如何用跨资产协方差衡量各期剩余敞口，以及用等量执行作比较。示例用固定系数求解单次清仓并模拟永久冲击。这里从历史滚动窗口估计两状态参数，对月度目标进行逐期开盘模拟。[GitHub](https://github.com/SparshGautam08/optimal-execution) · [执行源码](https://github.com/SparshGautam08/optimal-execution/blob/main/execution.py)

## 数据、状态与执行

- 免费日频数据来自 Yahoo Finance，经 yfinance（Apache-2.0）下载。ETF 池为 XLB、XLE、XLF、XLI、XLK、XLP、XLRE、XLU、XLV、XLY。SPY 用于划分市场状态，BIL 总回报用于计算超额夏普。预热从 2015-11-02 开始。样本内为 2018-01-02 至 2023-06-30，样本外为 2023-07-03 至 2025-12-31。跨越切分日时沿用持仓和策略状态。[Yahoo Finance](https://finance.yahoo.com/) · [yfinance](https://github.com/ranaroussi/yfinance)
- SPY 最近 21 个交易日总回报波动率与此前 252 个波动率值的第 70 百分位比较。最近 252 个交易日估计状态转移、条件协方差、相对振幅和平均美元成交额。按前一日收盘的状态分组估计下一交易日的统计量，样本较少时向总体统计量收缩。用状态转移概率推算后续各执行期的协方差与冲击系数。
- 每月首个交易日收盘后，用 126 个交易日的横截面动量和预测协方差求解多头目标，目标总权重 98%，单只上限 25%。默认用十个交易日完成调整。二次规划用协方差惩罚剩余目标偏差，同时减少交易金额平方带来的暂时冲击。每次执行后，使用最新已完成日线推算剩余轨迹。
- 信号和数量在当日收盘后生成，默认下一交易日开盘成交。开盘模拟按已定数量卖出，再以可用美元现金等比例缩减买单以覆盖费用。初始资金为 500 万美元。每笔买卖按成交金额扣除 1 个基点佣金和 2 个基点滑点，另扣暂时冲击。模型将滞后相对振幅除以滞后平均美元成交额，再乘 `impact_scale`，按该系数乘以实际成交金额的平方计费。
- 使用 `auto_adjust=False` 下按拆分归一、未复权现金分派的开收盘价。回报计算将当日现金分派加到收盘价。当日分派按除息前持仓在开盘成交后入现金，从下一次开盘起才可用于买入。美元现金余额不计息。`turnover` 为按前一收盘组合市值归一的买卖成交额之和，按年化汇总。`n_trades` 按实际成交的 ETF 与交易日计数。
- 缓存位于 `./data_cache/`。Yahoo 接口返回 JSON，脚本把 yfinance 返回的原表直接序列化为 CSV，在第一行记录 UTC 下载时间。首次运行和缓存重跑使用同一解析路径。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 参数与前视自查

- `PARAM_COMBOS_TRIED: 5` 包括默认策略、等分基准和三组仅样本内的稳健性检查。分别把执行风险系数从默认的 12 降至 9、升至 15，以及把佣金和滑点同时加倍。稳健性流程传入截至样本内结束日的原表，默认配置直接用于最终输出。
- 信号滞后与成交量。月初根据已结束的交易日识别。每个计划记录其决策日和成交日，并在成交时检查最少一个交易日的滞后。开盘只读取已经计划的数量和当天开盘价，现金约束也在开盘计算。
- 数据可用时间。只使用当日收盘后可见的日线、成交量与现金分派记录。状态阈值先滞后一日，每日状态样本在形成后不重标。没有需要另行对齐发布日期的宏观、财报或指数成分数据。BIL 只用于事后统计。
- 拆分与分派。模拟交易数量与估值使用同一拆分归一口径，按拆分比例改变单位不改变金额或收益。`Adj Close` 不参与模型或成交。开盘数量不依赖当日收盘。现金分派按旧持仓归属，开盘后到账。
- 样本分离。没有全样本拟合，策略和基准均滚动使用决策时点以前及当日的数据。样本外可以用已经发生的样本外历史更新统计量，不能改变参数。样本内敏感性结果与整体策略输出分别打印。

## 已知缺陷与局限

- 无独立非作者审查
- 固定 ETF 池为事后选取，包含幸存者偏差，未按每个月当时可见的产品池筛选，也不代表同一行业分类在全期保持不变。未纳入样本开始后才上市的 XLC。
- 样本外切分是回顾性设置，2023-07 至 2025-12 的结果受有限市场环境影响，缺少预先登记或实时检验。配置中的分段、状态定义与模型系数属于本研究设定。
- 原论文在模拟中给定可观测状态、临时和永久跨资产冲击以及终点清仓。这里用波动率分组近似状态，通过滚动凸规划执行月度目标，没有复现正交分解、贝尔曼递推、神经网络预训练和精调、CRRA 目标、永久冲击及暂时冲击的非对角项。[原论文](https://arxiv.org/abs/2306.08809)
- Yahoo 的现存日线、拆分、分派和成交量可能事后修订，缓存是下载快照，缺少逐日历史版本。美元成交额依赖价格与成交量的拆分口径一致。拆分或行业重组时，异常记录会影响滚动估计。
- 开盘价只代表日线开盘记录。分数份额、按模拟价格成交、按除息日入现金、同次模拟用卖出所得买入及零现金利息都是简化假设；没有订单簿、成交排队、开盘参与率限制、真实交收或税费。价格跳空或费用可能使月度目标仅部分完成。
- 冲击系数来自日内振幅和历史成交额，无逐笔交易用于校准冲击。流动性紧张时，模型可能低估实际成本。滚动协方差、状态概率和动量均依赖有限且不稳定的历史，等分基准只比较在同一配置目标下的执行方法。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

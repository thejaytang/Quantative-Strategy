# 1065_hamilton_jacobi_bellman_equation_arising

已回测 · 仅供研究 · 新策略，待审查

## 思路与论文来源

每月用过去的 ETF 收益估计跨资产均值和协方差。先按估计误差压低预期超额收益，再求解仅做多的均值–方差配置。SPY 和 EFA 分别代表美国与发达市场非美股票，IEF 代表中期美国国债，GLD 代表黄金，剩余权重分配给短期国库券 ETF BIL。

原文为 Daniel Sevcovic、Cyril Izuchukwu Udeani（2023）的 *Hamilton-Jacobi-Bellman Equation Arising from Optimal Portfolio Selection Problem*，arXiv 预印本采用 CC BY 4.0。 [论文主页](https://arxiv.org/abs/2308.02627) · [全文](https://arxiv.org/pdf/2308.02627) · [许可](https://creativecommons.org/licenses/by/4.0/)

原文从有限期限终端效用最大化出发，经 Riccati 变换把完全非线性的 HJB 方程化为拟线性抛物型方程，并在给定的正则性和有界条件下讨论解的存在唯一性。第 2 节以德国 DAX30（2017）为静态权重示例，展示风险厌恶系数对权重的影响。第 3 节用有限体积法计算 DARA 效用对应的解曲面。正文未给出可复现历史回测所需的报价数据源、完整样本日期、估计窗口或成交规则。

本策略采用第 2 节的静态二次目标和式（2）后讨论的最坏情形思想。用截至信号日收盘的 60 个交易日估计各资产相对 BIL 的日超额收益与样本协方差，按 252 个交易日年化。预期收益取滚动年化均值减去 0.5 倍年化均值的标准误，协方差取滚动点估计。这对应只对漂移设置逐资产区间。在风险资产权重非负且合计至多为 1 的约束下，最大化最坏情形超额收益减去 `φ/2` 倍组合超额收益方差。`φ=4` 取自原文图 1 的示例值。ETF、窗口、漂移区间、再平衡日与费用均为本研究事先设定。

## 开源同类实现

- **PyPortfolioOpt（MIT）**。阅读 `quadratic_utility` 对线性收益项和完整协方差惩罚的实现，与论文第 2 节的目标一致。本策略加入滚动漂移下界和 BIL 剩余权重，用 SciPy 自行实现优化与逐日开盘模拟。 [目标函数](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/objective_functions.py) · [许可](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- **Cvxportfolio（GPL-3.0-or-later）**。阅读 `ReturnsForecastError` 对历史均值标准误的惩罚和 `hello_world.py` 对历史预估、协方差和成本的处理。将标准误作为论文漂移不确定区间的尺度，并在独立模拟中用下一交易日开盘估值和成交。这里采用固定长度窗口、只做多和单期目标，成交摩擦由开盘预算扣减。 [收益模型](https://github.com/cvxgrp/cvxportfolio/blob/master/cvxportfolio/returns.py) · [回测示例](https://github.com/cvxgrp/cvxportfolio/blob/master/examples/paper_examples/hello_world.py) · [许可](https://github.com/cvxgrp/cvxportfolio/blob/master/LICENSE) · [PyPI](https://pypi.org/project/cvxportfolio/)

仅参考目标与估计方法，代码独立编写。用 `2308.02627 Sevcovic Udeani portfolio code GitHub replication`、`Hamilton-Jacobi-Bellman Equation Arising from Optimal Portfolio Selection Problem code replication`、`Merton portfolio HJB Python notebook` 和 `QuantConnect Quantopian monthly Markowitz historical covariance` 查阅论文附页、GitHub、教程及相关笔记，未找到 C507 的官方回测代码或直接复现包。

## 数据与复现

- 行情只用 yfinance 获取 Yahoo Finance 的免费日频 ETF 行情及公司行动。`auto_adjust=False` 保留供应商拆股复权的开盘和收盘报价，分红及资本利得分派按除息日单列，信号使用含分派的收盘到收盘收益。`Adj Close` 不用于信号、成交或计价。首次运行在 `data_cache/` 保存 yfinance 返回整表的原始 CSV 序列化，首行为 UTC 抓取时间，后续使用该快照。 [Yahoo Finance 历史行情与复权字段](https://finance.yahoo.com/quote/SPY/history/)
- 预热自 2007-06-01 开始。回测自 2008-01-02 至 2025-12-31。样本内为 2008-01-02 至 2017-12-29，样本外为 2018-01-02 至 2025-12-31，跨界延续已有头寸。
- 首个报告日及之后每月首个交易日开盘调仓，默认使用前一交易日收盘后可计算的目标。先用成交日开盘价重估旧头寸，再按开盘预算确定成交名义金额。单边佣金为 2 个基点，滑点为 3 个基点，均按各 ETF 实际成交名义金额扣除。预算覆盖买卖摩擦与成交后的头寸，现金余额保持非负。
- 除息日收盘时，把前一交易日收盘头寸应收分派计入现金，留待下次月度开盘调仓。基准首日开盘买入 SPY，分派在之后的月度开盘再投资，适用相同成交摩擦。超额夏普以 BIL 含分派的日收益为参照。年化换手率为各成交腿买卖金额绝对值之和占各自成交前开盘资产价值的比例，按 252 个交易日年化。每个非微量的 ETF 买入或卖出计为一笔成交。

在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。

## 样本内稳健性

`PARAM_COMBOS_TRIED: 8`。除默认规格外，分别把窗口改为 50 和 70 日、`φ` 改为 3 和 5、漂移惩罚倍数改为 0 和 0.75，并将佣金与滑点同时提高至 6 和 9 个基点。每次只改变列出的条件，七个方案的数据均在样本内截断。正式输出使用 `config.yaml` 的默认规格。

## 前视自查

- **信号与成交**。滚动窗口最后一行是成交日前一交易日，成交名义金额只依赖已知现金和开盘估值。扰动调仓日的收盘价与分派后，当日开盘成交权重和换手保持一致。
- **数据可得时间**。输入只有 ETF 行情与分派。日线收盘后才进入下一交易日的信号，除息日分派在当日成交完成后计入估值。无宏观数据发布或修订时滞进入信号。
- **拆股与复权**。只在相同拆股复权单位上计算价格比值和每份分派收益率。统一缩放一个 ETF 的两类报价与分派后，收益和成交所用价格比值保持一致。样本内 BIL 的反向拆股也用供应商调整收盘收益做了交叉核对。供应商后续更正仍是数据限制。
- **样本隔离**。截断至样本内的默认模拟与完整模拟的样本内逐日结果一致。所有敏感性方案只接收样本内行情，样本外继续使用固定参数的滚动估计。

## 已知缺陷与局限

- 无独立非作者审查
- ETF 样本是事后固定的存续产品集合。它没有使用当前成分股名单，但存在产品存续和资产类别选择偏差。样本外分界为回顾性划分，历史结果受当期市场状态影响。
- 本研究只实现静态子问题。未复现 DAX30 权重图、动态终端效用、状态依赖的风险厌恶、Riccati 方程、有限体积实验或原文的协方差不确定集合。目标衡量相对 BIL 的收益方差，区别于组合绝对收益方差。
- 短窗口均值和相关性估计会随市场状态变化，可能导致集中权重与高换手。用样本标准误设置漂移区间是研究假设，未校正自相关、厚尾或相关性的结构性变化。
- 开盘报价是模拟估值与成交基准。成交允许碎股，采用线性摩擦与即时成交假设，未模拟流动性、跳空后的执行延迟、市场冲击、实际税费及结算。分派在除息日收盘视为现金，缺少实际到账日，月间余额不计息。BIL 本身含费用且存在价格波动和利率风险。
- Yahoo 的单次快照没有逐时点版本。报价、分派或拆股字段可能事后更正，未逐笔校验发行人历史记录。固定的手续费和滑点也未随时段变化。

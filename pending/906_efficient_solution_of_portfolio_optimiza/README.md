# 906 | 行业 ETF 的投资组合降维与协方差稀疏化

已回测，待独立审查。

## 思路与来源

C324 的原论文为 Cassidy K. Buhler、Hande Y. Benson（2023），*Efficient Solution of Portfolio Optimization Problems via Dimension Reduction and Sparsification*（arXiv 版本，CC BY 4.0）。论文用 Yahoo Finance 的标普 500 股票日收盘收益，主样本为 2012-01-23 至 2019-12-31，共 374 只股票及 1,999 日，前 1,499 日用于训练，后 500 日用于测试。作者将均值绝对偏差（MAD）线性规划与 LSTM 分别用于预测 Markowitz 有效前沿的资产集合，并用相关性阈值和部分矩阵补全保留协方差矩阵的半正定性。另以 497 只股票的较短样本考察负相关。主要实验比较优化运行时间、迭代次数、预期风险收益与单日实现收益。[原论文](https://arxiv.org/abs/2306.12639)

每月以信号日收盘为止的 252 个交易日日收益计算样本均值与偏差。按预设收益权重分别求解六个多头、全额投资的 MAD 线性规划，合并所有正权重资产并纳入最高样本均值资产。对入选资产估计样本协方差。按论文算法 1，以绝对相关性大于 0.85 的边识别相连资产，把这些资产对应的完整协方差主子矩阵保留，其余资产仅保留方差。这个构造由一个半正定主子矩阵和非负对角元素组成。最后求解多头均值减风险厌恶系数乘方差的二次规划，目标权重总和为一，默认风险厌恶系数为 10。

本实现采用论文的 MAD 筛选、半正定矩阵补全和 Markowitz 目标。用 SciPy HiGHS 在固定网格上采样 LP 前沿，用 SLSQP 解单个风险偏好下的 QP，并把这些步骤放进逐月滚动的回测。标的为样本开始前已经成立的九只原始标普 500 Select Sector SPDR 行业 ETF。原论文的个股样本、参数单纯形完整路径、LSTM、MATLAB/Gurobi 性能实验均超出本实验覆盖范围。

## 开源同类实现

- **PODS 作者复现包（GPL-3.0）**。查阅 LP、稀疏化和组合实验脚本，对照了绝对偏差辅助变量、正权重并集和补全块。本文按论文算法独立实现，以固定网格和逐窗求解替代参数枢轴及静态实验，并用绝对相关保留正负链接。[仓库](https://github.com/cassiebuhler/PODS) · [LP](https://raw.githubusercontent.com/cassiebuhler/PODS/main/part2c_reducedLP.py) · [稀疏化](https://raw.githubusercontent.com/cassiebuhler/PODS/main/part2a_sparsifySigma.m) · [组合实验](https://raw.githubusercontent.com/cassiebuhler/PODS/main/part3_portfolioPerformance.m)
- **Hands-On Mathematical Optimization with Python 的 MAD 教程（MIT）**。对照了总权重约束及绝对偏差的线性化。示例用 Pyomo 和最低目标收益约束，本文用 SciPy 和论文的收益权重网格。[教程](https://mobook.github.io/MO-book/notebooks/02/03-mad-portfolio-optimization.html) · [源码仓库](https://github.com/mobook/MO-book)
- **PyPortfolioOpt（MIT）**。对照二次效用目标及长仓预算约束。本文用 SciPy 求解，并在二次规划前做降维及相关性补全。[PyPI](https://pypi.org/project/pyportfolioopt/) · [源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py)
- **LEAN 组合构建示例（Apache-2.0）**。只读对照滚动日收益与调仓接口。本文独立使用滞后一日的月初开盘模拟和现金约束。[示例](https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/MeanVarianceOptimizationPortfolioConstructionModel.py)

以上实现仅作研究参考。策略代码为独立实现，历史行情直接通过 yfinance 获取。

## 数据、成交与样本

- Yahoo Finance 免费日线与公司行动，经 yfinance（Apache-2.0）获取。固定标的为 XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY，以 SPY 的日线日期为交易日。SPY 为市场基准，使用相同开盘成交、费用和现金规则，每月初再投入已到账分配。BIL 的日总收益仅用于计算超额 Sharpe。[Yahoo Finance](https://finance.yahoo.com/) · [yfinance](https://github.com/ranaroussi/yfinance)
- 数据从 2010-01-04 开始，前段用于预热。回测区间为 2012-01-03 至 2025-12-31。IS 截至 2023-06-30，OOS 为 2023-07-03 至 2025-12-31。跨分界延续组合和现金状态。
- 默认月初首个交易日开盘成交。信号使用前一交易日或配置指定的更早收盘。用成交日开盘价以及开盘时可用现金定量，先卖再按剩余资金等比例缩减买入。买卖每边费用 2 bps、滑点 3 bps，均按开盘名义成交金额计。支持模拟零碎份额，现金收益为零。
- 使用 `auto_adjust=False` 的 Yahoo 拆股复权开盘价与收盘价。信号收益为当日收盘与当日除息现金分配之和除以前收盘减一。模拟按除息日前在手份额记应收分配，自除息起 60 日后首个交易日开盘转入可用现金。价格与每份分配使用 Yahoo 的同一拆股复权口径。
- 每日收盘计入应收分配估值。换手为每日买卖名义额之和占开盘可动用价值的比例，以每年 252 个交易日年化。成交数按单标的单边非零模拟成交计。
- 基于当前取回的历史数据，无法重建每个历史时点的 Yahoo 数据快照。首次运行将 yfinance 返回的原始表直接序列化为带 UTC 抓取时间首行的 CSV，缓存位于 `data_cache/`。后续以同一表复跑。

在本目录运行

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视自检

默认共运行 6 个参数组合。正式规格为配置中的 252 日、风险厌恶系数 10、相关阈值 0.85。仅在 IS 内分别检查风险厌恶系数 8 和 12、相关阈值 0.82 和 0.88，并用全标的密集协方差均值-方差组合作结构对照。各变体只改一项或切换至结构对照，正式规格事先固定。SPY 基准及 LP 扫描点属于预先定义的基准和算法步骤。

- **信号与成交时序**。窗口末端是成交日前一个交易日收盘。成交数量只用当日开盘、前一日保留份额和开盘可用现金。成交日收盘第一次用于当日收盘估值。
- **数据可得时点**。信号只用截至指定收盘的日线与已到除息日的分配事件。BIL 收益在评估时使用。应收分配有独立的现金延迟。
- **拆股与复权**。持仓以统一的拆股复权单位表示；对应价格与分配同步缩放时，历史比例收益和成交名义金额保持一致。使用显式除息分配，避免重复计入拆股或股息。
- **IS 与 OOS**。稳健性计算截断于 IS 末日，正式参数在评估前固定。OOS 的滚动估计仅使用相应信号日及此前的历史数据。

## 已知缺陷与局限

- 无独立非作者审查
- 研究时选定固定 ETF 队列。九只行业 ETF 在样本开始前已存在，现存基金样本、产品系列选择和事后确定的测试区间仍有选择偏差。行业覆盖随基金规则变化，结果无法代表具有逐时点成分及退市记录的标普 500 个股组合。
- OOS 起点取论文发布后的首个月初交易日，分界是回顾性的，窗口较短，市场环境与 IS 不同。
- 日开盘价与线性费用是简化成交模型。小额零碎份额、开盘价上的即时买卖、市场冲击、买卖价差的变动、容量和税费均有现实差异。现金零利率与分配延迟是建模假设，60 日可能早于或晚于真实支付时间。
- Yahoo 历史行情和公司行动可能修订或出错。拆股式复权还可能把特殊公司行动折算为连续价格，例如 XLF 的拆分式调整。模型依赖供应商统一口径，无法还原实物分派、历史报价单位或各除息事件的逐时点快照。
- 预期收益和协方差估计受统计噪声和市场切换影响。LP 网格可能漏掉有效前沿资产。稀疏化可能删除有用的对冲关系，阈值过高时可能退化为纯对角模型，部分补全也可能恢复弱相关或在某些窗口几乎保留全部协方差。无单标的集中度上限，费用可能因换手累积。
- 九只 ETF 与论文数百只个股的维度、相关结构和可分散性差异较大。有限 LP 网格、固定风险偏好、逐月组合和密集数值求解器均是研究改编。原论文的整条前沿、LSTM、静态风险收益比较及大规模稀疏求解速度不属于本实验。[原论文（CC BY 4.0）](https://arxiv.org/abs/2306.12639)


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

# 599_equilibrium_portfolio_selection_under_ut

## 论文与研究思路

Equilibrium Portfolio Selection under Utility-Variance Analysis of Log Returns in Incomplete Markets  
Yue Cao, Zongxia Liang, Sheng Wang, Xiang Yu，2025。  
[arXiv 原文](https://arxiv.org/abs/2511.05861) · [第 2–6 节全文](https://arxiv.org/html/2511.05861v2)

论文构建了一个由无风险债券和单一风险资产组成的不完全市场。风险资产的风险溢价受随机因子驱动，因子与资产价格的布朗运动冲击可能相关。目标是最大化未来累计对数收益的条件期望指数效用，同时惩罚其条件方差。由于该目标具有时间不一致性，作者通过局部扰动定义开环均衡，用耦合二次倒向随机微分方程（BSDE）刻画均衡。在相应的正则性假设下，论文给出独立冲击及有界仓位情形的存在性结果，以及小相关系数情形的二阶误差近似。

第 6 节用截断的均值回复高斯因子、欧拉离散和深度学习求解 BSDE，通过终端条件的均方误差训练网络，并用模拟路径比较策略及参数影响。实验使用两年模拟时域，基础参数为指数效用系数 ζ = 1、方差惩罚系数 γ = 0.1。模拟实验没有历史证券样本、真实成交或交易摩擦。一般相关情形的精确均衡仍存在求解困难，近似误差结果有额外正则性条件。

本研究保留指数效用、对数收益方差惩罚和状态条件分布，采用离散时间滚动配置。投资范围为 SPY、EFA、IEF、TLT、GLD、DBC 和 BIL，覆盖美股、发达市场股票、不同久期国债、黄金、商品和国库券。状态变量分别为 IEF 相对 BIL、TIP 相对 IEF 的 21 个交易日对数总收益，用于描述久期表现和通胀敏感债券相对表现。两者均为市场价格代理，受久期差异、流动性和风险溢价影响。

每月首个交易日收盘，取最近 120 个已经完成的历史情景。每个情景用历史信号日的状态配对下一交易日开盘起、到第 21 个交易日收盘止的多资产总收益。用历史状态窗口的标准差计算当前状态的标准化距离，并将高斯核权重与等权各混合一半。令 `g = log(Gw)`，其中 `G` 是各资产在情景内的总收益倍数，`w` 是期初配置。使用 SciPy SLSQP 最大化加权 `E[−exp(−ζg)/ζ] − (γ/2) Var(g)`。ETF 权重非负、和为 1，除 BIL 外单只目标上限为 35%，BIL 上限为 100%。持有期间权重可随价格漂移。

多资产场景、21 日目标时域、市场状态构造和长仓限制是本回测的建模选择。策略按月重新求解单期问题，省略了连续时间 BSDE、神经网络、模型中的布朗运动相关项和均衡检验，因此论文中的时间一致性和近似误差结论不适用于该回测。

## 开源同类实现

以论文全名及 `2511.05861 Cao Liang Wang Yu code replication notebook` 检索作者代码和复现包，结果为 none found。还使用 `portfolio log utility variance optimization`、`risk-constrained Kelly finite scenarios`、`QuantConnect mean variance portfolio construction` 和 `Quantopian portfolio allocation` 检索 GitHub、PyPI 和实例教程。

- PyPortfolioOpt（MIT）提供盒式权重边界、资金约束和二次效用组合求解。参考其把目标函数与资金约束分开的构造。该库的二次效用基于资产均值与协方差，本研究直接对历史组合对数收益情景计算指数效用和方差，并使用 SciPy 独立实现。[核心源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py) · [许可证](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- Busseti、Ryu 和 Boyd 的 Risk-Constrained Kelly Gambling（GPL-3.0）有限情景笔记本展示了先聚合资产的总收益倍数、再对组合取对数的情景构造。其模型使用模拟情景、期望对数增长和回撤概率约束。本研究使用随市场状态变化的真实 ETF 情景、指数效用和对数收益方差惩罚。仅参考数学思想，代码独立实现。[论文及配套代码入口](https://web.stanford.edu/~boyd/papers/kelly.html) · [代码库及许可证](https://github.com/cvxgrp/kelly_code) · [有限情景笔记本源码](https://raw.githubusercontent.com/cvxgrp/kelly_code/master/finite_outcome.ipynb)
- QuantConnect 的均值方差教程和 Quantopian 的配置范例作为检索对照，说明了目标收益约束下的最小方差配置。两者的求解和成交实现均未用于本策略。[QuantConnect](https://www.quantconnect.com/docs/v2/writing-algorithms/algorithm-framework/portfolio-construction/supported-models) · [Quantopian](https://github.com/quantopian/algorithm-component-library/blob/master/portfolio_allocation.py)

## 数据、成交与样本

- 数据为 Yahoo Finance 的公开日线，通过 yfinance 获取并缓存于 `data_cache/`。使用 `auto_adjust=True` 的复权开盘和收盘价，按总收益口径模拟分红再投资及拆并股。以复权单位计算分数份额；绝对价格水平不进入信号。TIP 只用于计算状态。宏观代理从当日可见的市场价格构造，避免了宏观统计数据的发布时间与历史修订问题。[yfinance 下载接口](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 预热数据从 2008 年开始。完整区间为 2010-01-04 至 2025-12-31，IS 截至 2017-12-29，OOS 从 2018-01-02 起。OOS 延续实际仓位和现金，每月按既定规则更新历史情景。
- 在每月首个交易日收盘后生成权重，默认下一交易日开盘成交。用成交日开盘价和当时组合价值定份额。每笔按开盘名义金额扣除单边费用 3 bps 和滑点 2 bps。先为全部费用留出资金，再成交，现金不为负。开盘前的价格变动归原有仓位，开盘至收盘的价格变动归成交后的仓位。现金余额不计息。
- 基准为首批开盘成交时同步买入并持有 SPY，按相同费率支付首次交易摩擦。超额 Sharpe 使用 BIL 的收盘到收盘日收益。换手率为成交买卖名义金额之和除以成交前开盘组合价值，再按每年 252 个交易日年化。成交数按 ETF 和成交日计数。
- 固定 ETF 名单使用当前可取得历史的基金。样本开始时这些 ETF 已上市，基金选择仍存在事后可用性偏差。指数成分变化反映在基金价格中，基金总体的退市和更换并未重建。

## 前视自查与稳健性

- **信号滞后。** 用信号日及以前的收盘计算状态，历史情景的结束时间最迟为信号日收盘。成交索引至少晚一个交易日。成交份额只使用当次开盘价，成交日收盘只用于盘后估值或后续信号。
- **数据可用时间。** 日线价格只在开盘模拟成交或该日收盘后使用。无另行发布或修订的宏观序列。BIL 同日收益只用于报告整理好的事后超额收益。
- **拆股及价格复权。** 开盘、收盘采用一致复权基准，信号和回测依赖同一标的的价格比率。未来统一缩放历史价格会在比率中抵消。按复权份额计价的假设包含分红再投资，历史数据源仍可能纠错。
- **IS/OOS。** 默认参数先固定，OOS 仅按固定窗口用已发生的数据更新。敏感性和替代运行在截断至 IS 末日的数据上执行。正式结果始终使用默认配置。
- 自查中，截断 OOS 数据后，已成交的 IS 目标权重逐笔一致。改动首次成交日及以后收盘价后，首次目标权重和成交份额一致。按标的重新缩放复权价后，IS 权重和日收益在数值容差内一致。逐笔核对正式回测的开盘成交，扣除费用及滑点后现金余额均非负。
- `PARAM_COMBOS_TRIED: 6`，含默认配置及五组 IS 稳健性检查。分别改变方差权重 γ 至 0.05 和 0.20、历史情景窗口至 100 和 140，以及将费用和滑点同时加倍。各检查只改动相应配置。

## 风险与复现

重叠历史情景减少了有效样本数。罕见或新出现的宏观状态缺乏相似历史，市场代理也可能失真。指数效用对下行尾部及估计误差敏感，数值优化所得为局部解。收益可能受到债券久期风险、股债同时下跌、商品期货展期以及开盘流动性影响。分数份额、固定费率和再投资是模拟假设。

已回测，待审。回测日志见 [logs/official_run.log](logs/official_run.log)。在本目录运行以下命令。首次运行下载公开数据，后续读取本地缓存。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

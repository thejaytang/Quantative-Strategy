# 705_doubly_robust_mean_cvar_portfolio

## 思路与论文

论文为 **Doubly Robust Mean-CVaR Portfolio**，作者 **Kei Nakagawa, Masaya Abe, Seiichi Kuroki**，2023 年。对应研究候选 C272。[arXiv](https://arxiv.org/abs/2309.11693) · [论文全文](https://arxiv.org/pdf/2309.11693)

在股票、债券和黄金 ETF 中，每月寻找一个同时兼顾多个尾部置信水平的组合。先用过去 1,260 个交易日的同步收益率作为等概率情景，在 95%、96%、97%、98% 和 99% 置信水平分别求条件在险价值（CVaR）的最小值。联合优化的目标为各水平 CVaR 相对其最小值的最大偏离，减去均值不确定性椭球内的最差期望收益。多水平 CVaR 降低对单一阈值的敏感性，均值惩罚降低配置对历史收益估计的依赖。

组合只做多、目标权重和为 1。单水平参考问题和联合问题共用名义日均收益下限，取同池等权组合的样本均值。均值估计协方差取窗口内日收益的样本协方差除以窗口长度，椭球半径取资产维度卡方分布 95% 分位数的平方根。小于 1 个基点的绝对参考 CVaR 用 1 个基点作归一化分母，防止接近零时相对偏离失稳。

论文 §5 使用 FF48 行业组合和 MSCI U.S. 对应股票样本，报告的样本外区间分别为 1981–2020 年和 2001–2020 年。§5.1 介绍 FF48 为月度收益，§5.2 则描述用最近五年日频数据估计模型，并每月滚动。这里统一采用日频 ETF 情景，保留论文的五年窗口、五个尾部置信水平和椭球均值惩罚。单水平参考值用 SciPy HiGHS 线性规划求解。联合优化用经验 CVaR 的最差尾部情景和椭球范数的切平面求解，保留分数尾部情景权重，并以各约束的最大违反量作为收敛条件。论文的有限样本界依赖独立样本与次高斯条件，ETF 的尾部与序列依赖使其难以直接用于本回测。 [论文全文](https://arxiv.org/pdf/2309.11693)

## 开源同类实现

- PyPortfolioOpt `EfficientCVaR`（MIT）。阅读 `min_cvar` 和 `efficient_return`，参考其单置信水平损失阈值、超额损失松弛变量与最低期望收益约束。本策略自行实现参考线性规划，再将各水平的归一化偏离和均值椭球纳入同一个目标。[源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py) · [许可证](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- Riskfolio-Lib `Portfolio.wc_optimization`（BSD-3-Clause）。阅读最差均值的椭球分支，参考用协方差范数扣减名义组合均值的表示。该实现与最差情形均值–方差模型配合，本策略将此项与多水平经验 CVaR 配合。[源码](https://riskfolio-lib.readthedocs.io/en/latest/_modules/Portfolio.html#Portfolio.wc_optimization) · [许可证](https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt) · [PyPI](https://pypi.org/project/riskfolio-lib/)

原论文复现代码检索为 `none found`。检索范围包括论文页、GitHub、PyPI、教程和 QuantConnect／Quantopian 笔记本。检索词包括 `"2309.11693" github code`、`"Doubly Robust Mean-CVaR Portfolio" Nakagawa replication QuantConnect Quantopian`、`Riskfolio-Lib worst-case ellipsoidal mean` 和 `PyPortfolioOpt EfficientCVaR`。上述项目用于对照数学建模，求解和回测代码为独立实现。

## 数据与回测口径

- 公开行情来自 yfinance。固定配置池为 SPY、XLK、XLF、AGG 和 GLD。BIL 的总收益用于计算超额夏普。下载区间为 2007-06-01 至 2025-12-31，按请求缓存于 `./data_cache/`，缓存记录 UTC 抓取时间。
- 回测从 2013-01-02 至 2025-12-31。样本内为 2013-01-02 至 2018-12-31，样本外为 2019-01-02 至 2025-12-31。默认参数预先固定，样本外继续使用当时可见的滚动窗口，策略跨分界连续持仓。
- 默认在上月最后一个交易日收盘后计算目标权重，于下一交易日开盘调仓。开盘时先将原仓位按开盘价计价，再以开盘可用资金和当时的开盘价确定换仓金额及其对应的分数份额。买入和卖出的总金额均计 2 bp 成本及 3 bp 滑点，预留换仓费用后现金非负。
- `auto_adjust=True` 的开盘价与收盘价采用一致的拆股和分红调整，以价格比值计算收益，视为分配再投资的总收益口径。基准为同池月度等权组合，采用相同开盘时点和费率。换手率按双边金额的一半年化，交易次数按调整产生的 ETF 买卖笔数计算，计入首次建仓。

## 前视自查与稳健性

- **信号与成交**。信号窗口严格截至成交日前的收盘，成交日开盘仅用于估值与换仓，成交日收盘用于事后计算当日收益。
- **数据可用时间**。信号只用已完成交易日的公开行情。BIL 只用于事后计算超额收益，首日使用开盘至收盘收益。模型不依赖宏观发布值或事后修订的基本面字段。
- **拆股与分红**。模型及换仓仅使用同一资产的相邻价格比和组合金额。发生在比较区间之后的复权事件若给价格两端施加同一比例，比例会抵消。分配在除息日按总收益代理入账，实际现金到账日可能不同。
- **样本分离**。两项椭球敏感性和费用压力测试均仅在样本内运行。正式结果使用预先固定的 95% 均值椭球，跨分界延续仓位。

`PARAM_COMBOS_TRIED: 4`，包含默认配置、90% 与 99% 的均值椭球，以及双倍执行摩擦（4 bp 成本和 6 bp 滑点）。基准为单独的固定比较组合。样本内敏感性用于观察对设定的依赖。

## 风险与运行

资产池由事后已知存续且有长历史的 ETF 构成，存在存续和选择偏差。SPY 与行业 ETF 的成分重叠，配置可能集中。99% 尾部虽然使用五年窗口，仍由少数极端日决定，市场结构和资产间相关性变化会影响配置。开盘模拟采用分数份额与固定滑点，未模拟逐笔成交深度、税费和实际分配到账安排。Yahoo 历史价格可能随数据维护而变化，缓存固定本次研究所用的行情快照。

在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。输出包含抓取时间、复权口径、样本内稳健性、正式分段指标和等权基准。末行是 `RESULTS_JSON`。策略已回测，研究结果待评审。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

# 778_ a_krasnoselskii_mann_proximity_algorithm

## 思路与论文

**A Krasnoselskii-Mann Proximity Algorithm for Markowitz Portfolios with Adaptive Expected Return Level**，Yizun Lin, Yongxin He, Zhao-Rong Lai，2024。[arXiv](https://arxiv.org/abs/2409.13608)

论文的 MPAERL 模型同时选择组合权重和预期收益水平。式 (7) 将组合预期收益约束在给定区间内，再最小化样本收益围绕该水平的波动与权重的 L1 惩罚。论文用 Krasnoselskii–Mann 松弛迭代和近端算子求解。实证使用 Kenneth R. French 数据库的六组月度研究组合，美国样本为 1971 年 7 月至 2023 年 5 月，欧洲样本为 1990 年 11 月至 2023 年 5 月。实证采用 18 个月移动窗口，每月用已有收益为下一月更新权重，并单独测试比例交易成本。论文指出市场冲击会影响实际成交价。[论文全文第 3–7 节](https://arxiv.org/pdf/2409.13608)

本策略保留 18 个月滚动估计与两侧预期收益约束。以月度简单总回报估计均值与协方差，两者均乘以 12 作算术年化。默认使用 3%–10% **年化**收益区间，借用论文的端点数值并改用适合纯多头 ETF 的年化尺度。权重非负、总和为 1、单只目标权重上限 35%。因此 L1 惩罚恒为常数，且用预期收益等式消去收益变量后，偏差目标等价于组合方差。使用 SciPy SLSQP 求解该二次规划。区间每月与当期可行收益范围相交，若两者不相交，则将预期收益设在最接近原区间的可行端点。资产池改为覆盖股票、房地产、国债、信用债、黄金和商品的美国上市 ETF。

## 开源同类实现

未找到该论文的官方代码或同式复现包。检索包括 arXiv 论文链接、作者 GitHub 主页，以及 GitHub、复现包、教程、QuantConnect／Quantopian 和 PyPI。使用的关键词包括 `2409.13608 GitHub code`、`KMPA MPAERL Markowitz replication`、`Markowitz mean variance QuantConnect Quantopian notebook`、`PyPortfolioOpt efficient_return` 和 `Cvxportfolio single period optimization`。[作者 GitHub 主页](https://github.com/laizhr)

- **PyPortfolioOpt（MIT）**。阅读 `efficient_return` 源码中的最小方差、外部给定的单侧收益下限和可行性检查。借鉴先检查收益约束可行性的做法。这里使用由滚动数据决定的两侧可行区间、单只权重上限及独立的月度成交模拟，求解器为 SciPy SLSQP。[实现源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- **Cvxportfolio（Apache-2.0）**。阅读原始 Hello World 示例中的历史均值、协方差估计滞后和比例交易成本处理，也参考其对开盘与收盘回测时点的区分。这里使用月末信号、次日开盘按实际漂移后的权重成交，费用在执行时扣除，组合目标来自 MPAERL 的双侧收益约束。[教程及实现](https://www.cvxportfolio.com/en/1.2.0/examples/paper_examples/hello_world.html) · [GitHub](https://github.com/cvxgrp/cvxportfolio) · [PyPI](https://pypi.org/project/cvxportfolio/)

以上为方法参考，策略代码独立编写。

## 数据、执行与前视自查

- **数据与范围**。仅使用 yfinance 获取 Yahoo Finance 的免费日线和公司行动数据，缓存于 `data_cache/` 并保留首次拉取的 UTC 时间。行情从 2007-07-01 起请求，预热期用于累计月收益。回测区间为 2010-01-04 至 2025-12-31，样本内截至 2019-12-31，样本外从 2020-01-02 开始。缺少资产行情时停止回测，避免以前值补齐产生虚拟成交。基准使用同一资产池每月等权，执行延迟和费用与策略一致。BIL 同时作为短债配置标的和超额 Sharpe 的比较基准。
- **信号滞后与可用时间**。当月最后一个交易日收盘后，仅用当时已完成的月度总回报估计权重。默认在下一交易日开盘成交，并以开盘价格变动计算调仓前的头寸市值。调仓前的头寸承受隔夜价格变动，调仓后的头寸承担当日日内变动。输入限于已公布的价格和当日生效的公司行动。BIL 的当日基准收益用于日终计算超额 Sharpe。
- **拆分、分配与成交数量**。使用 Yahoo Finance 拆分调整的开盘价和收盘价，另用除息日分红与资本利得分配构造总回报。隔夜因子为当日开盘价除以上一收盘价减去当日生效的每份分配，除息时以总回报口径模拟再投资。日内因子为当日收盘价除以当日开盘价。后续拆分对同一资产的分子和分母使用相同比例，信号只使用价格比率。调仓以开盘估值和费用预算决定经济份额，成交日收盘价只用于收盘记账和之后的信号。模拟假设可按开盘价成交并允许零碎份额。
- **费用与滑点**。单边每笔名义成交额扣 2 bps 费用及 3 bps 滑点，卖出和买入均计入。求解扣费后的仓位预算，现金余额保持非负。换手按买入与卖出的绝对成交额之和除以调仓前开盘总市值后年化，交易笔数按发生实际变动的标的计。指标按 252 个交易日年化。
- **样本内与样本外**。默认配置在运算前固定，样本外沿用同一规则并承接样本内期末头寸。每月仅估计截至信号时点的滚动均值和协方差。敏感性试验的数据在 2019-12-31 截断；官方结果始终使用默认配置。
- **幸存者偏差**。ETF 在回测开始前已上市，固定列表避开了用当前成分股倒推历史股票池的问题。资产池仍从今天有公开历史且持续存续的产品中选定，可能遗漏清盘或合并基金，存在事后选池与幸存者偏差。

## 稳健性与风险

`PARAM_COMBOS_TRIED: 7`。包括默认组合、两个邻近收益区间（2%–9% 和 4%–11%）、15 与 21 个月两个窗口、费用和滑点各提高至 10 bps 的压力试验，以及取消收益区间的全局最小方差对照。六项对照均仅运行样本内，等权基准单独计算。

短窗口的期望收益估计容易波动，收益约束可能使组合集中在少数资产；相关性突变、跨资产流动性变化和商品基金的展期成本也会影响表现。固定滑点无法刻画开盘市场冲击、排队、分配款到账时间和大额成交容量。Yahoo Finance 的历史行情及公司行动可能被修订。

## 运行

研究状态为已回测，待审（pending review / new）。

在本目录执行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

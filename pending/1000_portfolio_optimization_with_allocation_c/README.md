# 1000_ portfolio_optimization_with_allocation_c

仅作研究。已回测，待审查。

## 论文与策略

《Portfolio Optimization with Allocation Constraints and Stochastic Factor Market Dynamics》，Marcos Escobar-Anel、Michel Kschonnek、Rudi Zagst，2023。arXiv 版本采用 CC BY 4.0。 [论文](https://arxiv.org/abs/2303.09835)

论文研究不完备市场下带凸权重约束的连续时间期末幂效用最大化。第 3 节将原 HJB 方程写为对偶 HJBI 方程，并给出指数仿射可分条件。第 4.2 节使用独立 CIR 因子驱动分块风险协方差，且配置约束按资产类分离。风险资产的超额漂移与相应方差因子成比例。该节的候选配置依赖带凸极小化项的 Riccati 方程，论文将一般 CIR 情形的全局可解性与最优性证明留作后续工作。第 4.3 节另设多因子 OU 短率市场，用风险中性定价构造固定到期的零息债券。论文的例子为理论模型，无历史样本、ETF 回测、实证校准或可直接沿用的交易参数。

本策略保留随机风险因子、幂效用和凸配置约束。每月用近期数据估计 SPY 与 IEF 的两条 CIR 型方差过程和一条 OU 型短率过程，并用历史创新估计股债与因子的相关性。方差状态取现金分配计入后的日对数收益的指数加权方差。短率对预期超额收益的影响由各 ETF 对短率变化的滚动敞口与 OU 预测变化给出。用截至信号日可用的观测更新 21 个交易日的联合路径，在目标权重非负、单项不超过 100%、合计不超过 100% 的集合内最大化模拟期末财富的 CRRA 效用。余量持有现金。采用有限期离散模拟与滚动拟合，省略连续交易、对偶 HJBI、Riccati 解与固定到期零息债券定价。

## 开源同类实现

- 搜索论文全名、`2303.09835`、作者加 `replication code`，并在 GitHub、PyPI 和 QuantConnect / Quantopian 类资料中搜索 `Heston CRRA portfolio allocation constraints`，未找到 C416 的官方代码或直接复现。
- hestonpy（MIT）。阅读其资产配置示例与核心配置函数。示例以给定参数模拟单只 Heston 股票，并使用依赖剩余期限的 Riccati 型系数计算风险权重。参考了用有限期限效用和固定比例基准评估配置的思路。本实现用真实 ETF 数据滚动建模，在模拟情景上直接求长仓约束解，并独立实现成交。 [示例](https://github.com/SarcasticMatrix/hestonpy/blob/6889f6e0b211bd654ba5494bebf3920de2368703/example/asset_allocation/asset_allocation.py) · [配置函数](https://github.com/SarcasticMatrix/hestonpy/blob/6889f6e0b211bd654ba5494bebf3920de2368703/src/hestonpy/portfolio/strategies.py) · [PyPI](https://pypi.org/project/hestonpy/)
- PyPortfolioOpt（MIT）。阅读 `EfficientFrontier.max_quadratic_utility`，参考其将风险偏好和权重约束显式传给优化器的设计。该函数优化均值与协方差的二次目标。本实现优化联合模拟下的期末幂效用，允许持有现金。 [实现](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py)

策略代码独立编写。

## 数据与执行

- 只使用 Yahoo Finance 的免费日线。SPY 为美国大盘股票代理，IEF 为中期美国国债代理，`^IRX` 为 13 周美国国库券收益率代理。通过 yfinance（Apache-2.0）读取并缓存未经策略处理的表。 [SPY](https://finance.yahoo.com/quote/SPY/history/) · [IEF](https://finance.yahoo.com/quote/IEF/history/) · [^IRX](https://finance.yahoo.com/quote/%5EIRX/history/) · [yfinance](https://github.com/ranaroussi/yfinance)
- 2003 年起预热，评估样本为 2005 年初至 2025 年末。样本内截至 2018 年末，样本外从 2019 年初起。样本外沿用样本内的回测结余和仓位，每月用当时可用的滚动数据重新估计因子。
- 月末收盘计算信号，之后第一个交易日开盘用开盘报价和当时的资产市值定量。手续费和滑点各为单边 2 和 3 个基点，按 ETF 成交名义金额扣减。扣减后按目标权重分配剩余资产，现金余额须保持非负。基准每月以相同时点和费率恢复 60% SPY、40% IEF。按买卖两边名义额除以成交前资产计单日换手，输出年化换手和有成交的 ETF 笔数。
- `auto_adjust=False`。ETF 使用 Yahoo 已按拆分调整的开盘与收盘报价。现金股息及资本利得分配计入除息日的历史收益，持仓产生的分配于当日收盘入现金。信号和实际回测均只用价格比值计算收益或持仓市值变化，历史报价的统一拆分缩放在比值中抵消。开盘定量只读取开盘报价，除息日分配进入收盘估值。
- `^IRX` 每日收盘报价额外滞后一个 ETF 交易日用于信号。周末或缺报只向前沿用最近报价。现金使用上一收盘已可用的短率，按实际日历天数计息。超额夏普用相同的短率收益序列计算。

## 运行与前视自查

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

正式参数在回测前固定于 `config.yaml`。实际运行了 5 组参数，包括默认配置，以及仅在样本内运行的风险厌恶系数 4 和 6、315 日拟合窗口、双倍成本和滑点。默认风险厌恶系数为 5，拟合窗口为 252 个交易日。样本内敏感性结果不用于选择正式参数。

前视自查覆盖信号滞后、数据可用时间、拆分及样本内外隔离。对比了截断行情与完整行情产生的早期信号。扰动成交日收盘和当时尚未纳入模型的短率报价，检查目标权重、开盘定量和现金计息是否保持一致。对两只 ETF 的整段报价和分配分别统一缩放，检查归一化收益和成交结果。限制拟合数据只到样本内终点后，比较两次生成的样本内权重。正式回测在样本分界处延续持仓与现金。

## 已知缺陷与局限

- 无独立非作者审查
- SPY 与 IEF 是事后固定选出的、持续存在的美国 ETF，存在产品选择和幸存者偏差。仅覆盖美国股票和中期国债两个风险资产，无法反映其他市场或退市产品。
- 样本外分界和测试期间都是回顾性设定，不能替代真正的前瞻样本。滚动窗口内的预期收益、均值回归和相关性可能不稳定。
- 拟合以日线指数加权方差代理潜在因子，采用离散 CIR 型和 OU 型过程、相关高斯创新及固定长度预测期。方差下限和相关矩阵收缩是数值简化。模型可能低估跳跃、尾部相关性和结构突变。短端利率只能部分解释 IEF 的久期及收益率曲线风险。
- 联合股债模拟与论文分开的 CIR、OU 理论市场有别。模拟中单次配置持有至期末，没有期中再优化，不复现论文的 HJBI 对偶、指数仿射可分性、Riccati 系统和零息债券定价。
- 开盘成交假设允许小数份额和即时把卖出所得用于买入。现金按短率代理计息，股息在除息日收盘入现金，与实际到账日可能有差异。固定费率忽略开盘深度、市场冲击、税费与现金收益差异，也未建模停牌和未完全成交。
- Yahoo 可能更正历史行情、分配与短率报价。缺报按前值处理，历史快照不含逐日修订版本和原始发布时间。短率按 91 天贴现收益率近似换算，实际短期现金收益会有偏差。
- 下载区间内两只 ETF 均无拆分记录，拆分处理的自查基于统一缩放。

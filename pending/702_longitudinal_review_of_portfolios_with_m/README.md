# 702｜哥伦比亚与拉美资产的滚动最小方差组合

## 论文与策略思路

Genjis A. Ossa, Luis H. Restrepo，2025。*Longitudinal review of portfolios with minimum variance approach before during and after the pandemic*。[arXiv 2507.15111](https://arxiv.org/abs/2507.15111)

论文使用 Grupo Aval 金融门户的日度数据。作者根据 2024-01-17 的成交情况选出 Bancolombia 普通股、优先股、Ecopetrol 和 ISA，用 2015–2023 年的完整历史及多个重叠子区间分别估计协方差。作者以 ICOLCAP 为市场参照、哥伦比亚 TES 2024 为无风险参照，用 CAPM 估计预期收益，再借助逆协方差矩阵构建有效前沿并分析最小方差组合。各区间的权重由该区间的完整数据估计，结果用于描述各阶段的风险变化。固定在样本结束后的一天选股、两类股份来自同一发行人，以及区间交叠，均限制了结论的外推。

本实现保留日收益样本协方差与最小方差目标。每月首个交易日收盘后，用截至当天的最近 252 个交易日日收益估计协方差矩阵 `Σ`，求解 `min wᵀΣw`，约束为权重非负且总和为 1。权重由四个标的的方差与两两协方差共同决定。用 SciPy SLSQP 直接求约束最优解，省略 CAPM、目标收益、有效前沿和资本市场线。以美国上市的 ADR 和 ETF 替换本地报价，以美元衡量收益和风险。等权基准使用相同标的、调仓日、成交规则和费用，以比较协方差配权与等权的效果。

## 开源同类实现

用 `"2507.15111" github code replication Ossa Restrepo`、`"REVISIÓN LONGITUDINAL DE PORTAFOLIOS" Ossa Restrepo Excel datos Github codigo`、`long only global minimum variance rolling monthly Python PyPortfolioOpt PyPI` 和 `QuantConnect Quantopian rolling minimum variance portfolio optimization notebook` 检索论文配套代码、复现包、教程和示例。论文专属复现包为 none found。以下参考仅用于比较目标函数和执行设计，策略代码独立编写。

- **PyPortfolioOpt（MIT）**。阅读 `EfficientFrontier.min_volatility()`。该函数直接用协方差定义方差目标并约束权重和为 1，可以省掉论文中为构建前沿而引入的预期收益。这里用 SLSQP，并独立定义滚动日期、开盘成交和费用结算。[求解器源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py) · [PyPI](https://pypi.org/project/pyportfolioopt/) · [许可证](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE)
- **OptimalPortfolios（MIT）**。阅读随包示例 `production_quickstart.py`。示例为每个决策日单独估计协方差，并将权重实施推迟一个观测期。示例按月度输入、季度调仓，用 EWMA、权重上限和随包数据。这里按日频用样本协方差，逐月形成权重，按下一交易日开盘价计算成交数量，并独立下载公开行情。[示例源码](https://raw.githubusercontent.com/ArturSepp/OptimalPortfolios/main/examples/getting_started/production_quickstart.py) · [PyPI](https://pypi.org/project/optimalportfolios/) · [许可证](https://github.com/ArturSepp/OptimalPortfolios/blob/main/LICENSE.txt)
- **QuantConnect LEAN（Apache 2.0）**。查阅组合构建模块的历史收益窗口及优化器接口。示例默认允许多空，并向优化器传入目标收益。这里用仅做多的全局最小方差目标，以及独立的日线开盘模拟。[组合构建模块](https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/MeanVarianceOptimizationPortfolioConstructionModel.py)

## 数据与样本

- 四个风险标的为 CIB（样本期内为 Bancolombia ADR）、EC（Ecopetrol ADR）、COLO（哥伦比亚股票 ETF，样本期代码 GXG）和 ILF（拉美股票 ETF）。Yahoo 以 COLO 提供同一基金的连续历史。该基金在样本期间曾更换跟踪指数。BIL 仅用于超额夏普。[基金换码公告](https://www.sec.gov/Archives/edgar/data/1432353/000143235325000338/ck0001432353-20250523.htm) · [COLO 基金沿革](https://www.globalxetfs.com/funds/colo)
- 使用 yfinance 获取免费公开的 Yahoo Finance 美元日线、拆分和现金分派，原始快照缓存于 `data_cache/`。程序输出下载时间和快照哈希。逐日校验完整报价和美国股票交易日，包含提前收市交易日、2018-12-05 临时休市及自 2022 年起的六月节休市。[yfinance 下载文档](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html) · [临时休市公告](https://ir.theice.com/press/news-details/2018/New-York-Stock-Exchange-to-Honor-President-George-H-W-Bush/default.aspx) · [六月节休市安排](https://ir.theice.com/press/news-details/2021/NYSE-Group-Announces-2022-2023-and-2024-Holiday-and-Early-Closings-Calendar/default.aspx)
- 预热起于 2013-10-01。样本内为 2015-01-02 至 2019-12-31，样本外为 2020-01-02 至 2023-12-29。切分点前后延续原有仓位，样本外协方差仍逐月滚动更新。样本外是回溯式时间切分，论文发表于样本结束后。

## 成交与计量

- 收盘生成目标权重后，默认等待 1 个交易日。下一交易日开盘先按开盘价计量旧仓，再预留费用并计算分数股等价数量，按同一开盘价模拟成交。先结算卖出，再用可用资金买入。每笔买入和卖出按成交金额扣 5 个基点佣金和 5 个基点滑点。未投资现金按零利率处理。
- `auto_adjust=False` 保留 Yahoo 已统一拆分单位的开盘价和收盘价。除息日开盘把分派加到开盘前的旧仓，并模拟以开盘价再投资。故开盘前的总收益因子为 `(当日开盘价 + 当日分派) / 上日收盘价`，盘中因子为 `当日收盘价 / 当日开盘价`。估值、协方差和 BIL 参照都使用同一规则。模拟按除息日计入分派的经济价值，实际发放和再投资日期、预扣税及 ADR 费用可能不同。
- 交易笔数按发生买卖的标的逐只统计，包含初次建仓。年化换手为各日买卖金额之和除以当日调仓前开盘组合价值所得比例的日均值，再乘 252。夏普以零利率计算，超额夏普使用组合日收益减同期 BIL 日总收益后的均值和标准差。最大回撤包含各报告期的起始价值。

## 前视自查与稳健性

- **信号滞后**。协方差窗口以信号日收盘为右端点。成交数量只用已排定的权重、成交日开盘行情和开盘前后的资金状态。成交日收盘行情用于日末估值及其后信号。
- **数据可用时点**。使用已结束交易日的收益和除息日开盘生效的公司行动。没有宏观、财报或持仓披露输入。BIL 仅用于事后计算。同一 Yahoo 快照缺少逐条公告和修订版本，无法重建实时数据到达记录。
- **拆分与价格调整**。使用拆分单位一致的行情和分派，避免将拆分跳变当成收益，也避免依据全样本复权因子的水平定成交数量。未来拆分统一缩放历史价格及每单位分派，收益率和成交金额对该单位变化保持不变。
- **样本边界**。默认 252 日窗口和费用固定。稳健性计算只读取截至 2019-12-31 的行情，对 210 日、294 日以及默认窗口下佣金和滑点各加倍分别回测。官方结果使用默认配置。`PARAM_COMBOS_TRIED: 4` 包含默认及三个样本内变体，等权基准单独对照。

自查实测覆盖从信号到成交的日序、成交日收盘价扰动、成交资金及费用核对、拆分单位缩放，以及截去样本外数据后的样本内结果一致性。

## 偏差与风险

标的池是研究时选定的固定代理组合，存在幸存者和选择偏差。未重建逐时点的上市、退市或标的资格规则。ETF 间以及 ETF 和 ADR 间可能有重叠敞口，美元标价也保留拉美汇率、行业和政治风险。样本协方差在市场突变时可能失效，组合允许集中于个别标的。固定费率和开盘价成交假设无法体现开盘流动性、交易冲击或大额调仓的分批执行。

已回测，待审查。在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。运行输出包含样本内、样本外、全期和基准指标，末行是 `RESULTS_JSON`。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

# 723_ kendall_correlation_coefficients_for_por

已回测，待审查。该策略用滚动 Kendall 秩相关估计跨资产联动结构，再以折外收益估计各风险方向的方差。每月求解仅做多、权重和为 1、单只 ETF 上限为 25% 的全局最小方差组合。研究问题是短样本下的协方差估计能否降低组合波动。基准为相同资产池、调仓频率和成交规则的等权组合。

## 论文来源与复现范围

Kendall Correlation Coefficients for Portfolio Optimization — Tomas Espana, Victor Le Coz, Matteo Smerlak, 2024. https://arxiv.org/abs/2410.17366

论文用成对观测差的符号构造 Kendall 相关矩阵，并在第五节提出 Kendall ICVC。十折中逐次用其余折估计特征向量，将留出折收益投影到这些方向上估算方差，按特征值排名跨折平均，再做保序回归。最后将清洗后的方差与整个滚动窗口的 Kendall 特征向量合成矩阵。论文比较了随机矩阵理论下的多种方法。其模拟用股票样本相关矩阵生成厚尾 Student-t 数据，实证使用 2000–2024 年美洲、欧洲及亚太高流动性股票。主实证用 500 只北美股票、1,000 个交易日估计窗口和 60 个交易日的非重叠测试区间，主要评估标准化收益的样本外方差。论文也报告了局限，相关矩阵转成协方差后可能损失小特征值方向的信息，优势随资产数与窗口长度之比及地区而异。[论文全文与附录](https://arxiv.org/html/2410.17366)

本实现保留截面波动归一化、Kendall 特征向量和十折保序谱清洗。每折只用其余折估算均值和各列尺度，留出折按同一尺度转换。最终用原始总回报日收益的滚动标准差恢复各标的的风险量纲。28 只 ETF 与 60 天窗口的比例约为 0.47，接近论文主实证的 0.5。ETF 资产池、月度调仓和权重约束是本研究的选择。仅复现最小方差分支。双曲正切核、随机矩阵旋转不变估计、特征值截断及论文的其他组合信号均省略。未采用候选摘要中的正弦映射，谱校准对应论文第五节。

## 开源同类实现

在 arXiv 论文、作者页、GitHub、QuantConnect、Quantopian 和 PyPI 检索。原论文的公开复现代码为 `none found`。检索词包括 `"Kendall Correlation Coefficients for Portfolio Optimization" Espana Le Coz Smerlak code replication github`、`"2410.17366" Python github replication portfolio Kendall covariance`、`"Kendall ICVC" github code portfolio cross validation` 及 `Kendall correlation portfolio covariance minimum variance QuantConnect Quantopian notebook`。[作者研究页](https://tomasespana.github.io/)

- PyPortfolioOpt（MIT），阅读了 `min_volatility` 和风险模型中的谱修复。参考了将协方差估计与带预算约束的优化分开的接口。该库用 CVXPY 求解且提供将负特征值归零的谱修复，本实现独立用十折投影估计特征值，并用 SciPy SLSQP 求解。[优化源码](https://raw.githubusercontent.com/PyPortfolio/PyPortfolioOpt/main/pypfopt/efficient_frontier/efficient_frontier.py)、[风险模型源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py)、[PyPI](https://pypi.org/project/pyportfolioopt/)、[许可证](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE)
- Quantopian Algorithm Component Library，阅读了 `portfolio_allocation.py` 中直接对样本协方差求逆的最小方差权重函数。把它作为论文无做空约束解的实现对照。本研究使用有约束的二次优化和独立的月度开盘成交模拟。许可未确认，仅参考思路。[组合配置源码](https://github.com/quantopian/algorithm-component-library/blob/master/portfolio_allocation.py)
- Bartz 的 ICVC 原始论文用于核对折外方差按排名汇总及保序回归步骤。两个开源实现均未复制代码。[Cross-validation based Nonlinear Shrinkage](https://arxiv.org/abs/1611.00798)

## 数据与回测设置

- 使用 yfinance 拉取公开美元计价 ETF 日线和分配事件，并将数据及抓取时间保存在本目录 `data_cache/`。资产池覆盖美国宽基和行业、发达及新兴市场股票、国债和信用债、贵金属、商品及美元。BIL 只用于计算超额夏普。
- 预热自 2009-01-01 开始。样本内为 2010-01-01 至 2017-12-31，样本外为 2018-01-01 至 2025-12-31，均按实际交易日计。样本外接续样本内组合，每月继续滚动估计，参数固定。
- 每笔成交按名义金额收取 5 bp 成本及 5 bp 滑点，买卖两侧分别收取。模拟按开盘价计算数量，以可用现金及卖出净额支付买入和费用。允许分数单位，现金不计利息。换手按双边成交额除以调仓前开盘组合价值并按年折算，成交笔数按有实质成交的 ETF 逐笔计。
- 波动率和夏普以 252 个交易日年化。普通夏普用日组合收益，超额夏普用扣除 BIL 同日收益后的日收益。最大回撤从各区间起始价值开始计算。

## 前视偏差自查

- **信号与成交**。每月首个交易日用上月最后一个交易日及之前的收盘数据生成信号。默认滞后一个交易日，于该月首个交易日开盘成交。隔夜价格变动先归于原组合。开盘组合价值、费用和成交数量均只用开盘前已有仓位与本日开盘价格计算，当日收盘价只用于成交完成后的估值及其后信号。
- **数据可用时间**。收益和风险估计只使用信号日及之前的收盘行情及已生效公司行动。分红、资本利得分配按除息日开盘对隔夜持仓做等价再投资，早于实际现金到账的差异是总回报估值假设。BIL 的同期总回报只用于事后指标，不进入信号或配置。
- **拆股与复权**。使用 `auto_adjust=False` 的 Yahoo 拆股归一化 OHLC。策略用相邻日价格比例及除息日分配逐日向前构造总回报开盘和收盘指数。未来拆股的共同缩放在过去价格及分配比例中抵消。模拟按该指数开盘使用分数单位，不用绝对历史价位选标的。公开历史数据可能包含事后更正和企业行动数据误差。
- **样本内外隔离**。ICVC 十折全部在当前信号的历史窗口内，并独立拟合每折变换。窗口和执行参数在运行前固定。敏感性只跑至样本内末日，交易轨迹延续到样本外的只有正式策略及基准。

用缓存行情变动成交日收盘价、缩放拆股前的价格和分配、调整除息日分配并截断样本内数据，分别检查了开盘成交数量、复权比例、分配生效时间和样本内调仓日程。

## 稳健性与风险

`PARAM_COMBOS_TRIED: 5`，含一套正式配置及四套仅样本内的检查。窗口邻域采用 45、75 个交易日。方法对照固定 60 天和执行规则，改用 Pearson 特征向量的 ICVC。成本压力情景同时将佣金和滑点加倍。等权基准独立计量。

固定名单中的 ETF 均在回测起点前已上市。名单未覆盖历史上清盘的基金，存在基金存续偏差及事后选取代表性资产的局限。ETF 间有相关性及成分重叠，风险最小化会偏向低波动资产，可能对利率、美元和资产相关性突变敏感。十折估计在短窗口中方差较大，仅做多和权重上限会削弱不同估计器间的差异。分数单位、除息日再投资和固定摩擦假设无法刻画真实流动性、分配到账延迟、税收及开盘冲击。

从本目录运行：

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

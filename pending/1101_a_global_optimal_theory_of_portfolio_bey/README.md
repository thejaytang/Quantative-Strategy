# C561 全球组合配置（R–σ–H）

研究状态为已回测，待审查。每月在股票、美国国债、黄金、地产和商品 ETF 中配置纯多头组合。以收益、方差和 Hurst 指数分别生成三个权重向量，取其重心作为目标配置。

## 论文与策略

- **A Global Optimal Theory of Portfolio beyond R-$\sigma$ Model**，Yifan Liu、Shi-Dong Liang，2026 年 arXiv 版。该条目同时列出期刊出处 Front. Econ. China 2020, 15(1), 124–139。预印本采用 arXiv 非独占分发许可。 [条目](https://arxiv.org/abs/2601.00281) · [全文](https://arxiv.org/html/2601.00281) · [许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)
- 论文使用 2013-01-04 至 2018-04-27 的上证综指日对数收益（1292 个日观测）说明 Hurst 估计，并用同一时期的云南白药、贵州茅台和科大讯飞演示局部最优权重及其重心与内心。文中还汇总了 1 至 10 日收益间隔下的配置。实证章节给出了资产与日期，未注明行情供应商，也未给出逐月模拟撮合和样本外评估。 [论文第 3–4 节与附录](https://arxiv.org/html/2601.00281)
- 对每个滚动窗口，用日简单总回报估计均值向量与样本协方差，用日对数总回报估计个别 ETF 的 Hurst 指数。DFA 一阶去趋势法将去均值累积序列按固定尺度切成不重叠区段，在线性拟合后取全体残差的均方根，再回归对数波动量对对数尺度。尺度为 6、8、12、16、24、32、48 个交易日，舍弃每个尺度末端的不足一段数据。按论文式 (23) 直接最大化加权 Hurst 指数。 [论文第 3 节与附录](https://arxiv.org/html/2601.00281)
- 预期收益和 Hurst 的线性目标在全额投资、纯多头的约束下可直接把各自权重给最高分资产，并列时等权。最小方差权重用 SLSQP 求解。三个顶点按式 (26) 各占三分之一。本文对美国 ETF 逐月滚动估计，使用固定短窗口和单日收益间隔。式 (8) 的加权 Hurst 下限、解析解以及多时间间隔的平均权重与子空间交集属于原文的其他方案。 [论文第 2–4 节](https://arxiv.org/html/2601.00281)

## 开源同类实现

- 作者代码与同论文复现包的检索结果为 `none found`。查询了 arXiv 的代码区、GitHub、PyPI、教程和 QuantConnect/Quantopian 相关笔记，检索词包括 `"2601.00281" (github OR code OR replication OR notebook)`、`"A Global Optimal Theory of Portfolio beyond" "Liang" code implementation`、`"R-σ-H" Yifan Liu Shi-Dong Liang portfolio` 和 `"Hurst exponent" Markowitz portfolio optimization notebook`。
- **PyPortfolioOpt（MIT）** 的 `EfficientFrontier.min_volatility()` 展示如何以样本协方差定义二次目标、设置权重和为一，并与最大 Sharpe 目标区分。本策略用 SciPy 独立求解最小方差，另外计算收益和 Hurst 顶点，再按论文公式组合。 [仓库](https://github.com/PyPortfolio/PyPortfolioOpt) · [源文件](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- **nolds（MIT）** 的 `dfa()` 展示如何由累积序列、局部去趋势和对数尺度拟合求得指数。本策略按论文使用不重叠区段，固定七个尺度，以普通最小二乘一次计算各 ETF 的指数。两个项目仅供方法对照，策略代码均为独立编写。 [仓库](https://github.com/CSchoel/nolds) · [源文件](https://github.com/CSchoel/nolds/blob/main/nolds/measures.py) · [PyPI](https://pypi.org/project/nolds/)

## 数据与回测

- 免费日线来自 Yahoo Finance，经 `yfinance` 1.8.0（Apache-2.0）拉取。资产池是 SPY、QQQ、IWM、EFA、EEM、IEF、TLT、GLD、VNQ、DBC。SPY 从同一日开盘买入后持有，起始成交按相同费率计费。BIL 的日总回报仅用于计算超额 Sharpe。 [Yahoo Finance](https://finance.yahoo.com/) · [yfinance](https://github.com/ranaroussi/yfinance)
- 下载范围为 2007-06-01 至 2026-10-31（含），早期数据用于预热。绩效样本为 2009-01-05 至 2026-10-30。样本内（IS）截至 2019-12-31，样本外（OOS）从 2020 年首个交易日起延续至样本末。样本外延续既有头寸。
- 每月首个交易日收盘后，用包含该日的最近 252 个已完成日收益计算目标。配置中默认滞后一整个交易日，在下一交易日开盘按当时组合市值与开盘价确定成交数量。单边交易成本 5 bps、滑点 5 bps，买卖均计。模拟先卖后买，买入按可用现金同比例缩减。闲置现金收益为零。
- Yahoo 历史开盘价与收盘价采用一致的拆股基准，下载时设置 `auto_adjust=False`。总回报价格按标的各自向前累积，除息日以当日现金分配（股息及如有的资本利得分配）和上一收盘价计算调整因子，开盘与收盘共用该因子。除息日换算使用开盘前可知的分配，历史价格和现金分配的拆股基准在同标的价格比值中抵消。全部计算按各日价格比值和比例头寸进行。 [Yahoo 复权规则](https://stage.help.yahoo.com/kb/adjusted-close-sln28256.html)
- Yahoo 接口返回 JSON，`data_cache/` 按标的和日期范围完整保存 yfinance 返回的原始表格 CSV，首行记录各自的 UTC 抓取时间。输出 `DATA_FETCHED_AT` 为实际使用的各文件抓取时间中的最晚值。已缓存文件供原样重跑。
- `PARAM_COMBOS_TRIED: 5` 包括默认的 252 日重心，以及四个仅计算 IS 的变体，即 189 日重心、315 日重心、252 日内心和 252 日收益/最小方差双顶点等权。最后一个变体用于检查 Hurst 顶点对配置的影响。所有样本外指标均来自预先固定的 252 日重心参数。
- 年化采用 252 个交易日。换手为每次成交买卖总名义额除以成交前开盘组合市值，再按周期交易日数年化。成交笔数按有实际金额变动的标的和交易日计。

在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。脚本打印 IS、OOS、全期、SPY 基准和 IS 稳健性结果，并以 `RESULTS_JSON` 结尾。

## 前视自查

- 每个信号只切取至当日收盘为止的尾部窗口。开盘成交与收盘估值分步执行。改动成交日收盘只会改变估值及后续信息，该日开盘换算与该笔目标保持一致。
- 日线收盘信号滞后至下一交易日开盘。总回报换算使用除息日已知的分配与上一收盘，BIL 仅为事后指标输入。模型输入为已完成的市场日线和除息分配。
- 开盘与收盘使用同一拆股基准与向前累积的除息因子。换算开盘时使用当日开盘、前一收盘和已知分配。后续公司行动对历史价格和分配的等比例改写在收益计算中抵消。
- 变体只接收截到 IS 末日的价格。默认参数在运行前固定，OOS 每次仅使用该时点之前的滚动数据。OOS 采用历史切分，可用于回顾式检验。

## 已知缺陷与局限

- 无独立非作者审查
- 固定 ETF 池按今日所知进行回溯选择。基金幸存、品类选择和较长可用样本都可能影响结果。SPY 是股票基准，风险构成与跨资产策略不同。
- OOS 是事后划分，样本包含论文 2026 年 arXiv 版之前的年份。跨资产 ETF 配置与原文中国股票示例的数据、资产、收益间隔和评估过程都不同，未进行原文解析约束或多间隔子空间的复现。
- Yahoo 历史行情和公司行动可能修订，公开快照没有逐日历史版本或公告时间。除息日分配按通常披露时点处理，特殊历史分配的公告和修订未逐项还原。
- 总回报单位通过除息日因子近似即时再投资，忽略实际到账日期和税费。成交使用日线开盘报价、分数单位、同场卖出与买入及固定比例摩擦。真实开盘价差、成交量、冲击、交易结算以及超额现金利息均未建模。
- 样本均值、协方差和短窗 Hurst 均有估计误差。线性顶点可能集中在同一资产，风险相关性也可能在压力期快速上升。Hurst 衡量尺度关系，策略把它作为配置特征，其与未来风险溢价之间的关系尚不确定。
- 论文把重心与内心作为几何折中。重心最小化到顶点的平方欧氏距离之和，式 (25) 的未平方距离和对应几何中位数。本文按式 (26) 报告重心策略，回测无法证明几何或经济意义上的全局最优。 [论文第 3 节](https://arxiv.org/html/2601.00281)

# 727 隐截断偏正态 Black–Litterman 大类资产配置

已回测，仅供研究，待 Gatekeeper 审阅。

## 论文与策略思路

Jungjun Park、Andrew L. Nguyen（2023），*Black-Litterman Asset Allocation under Hidden Truncation Distribution*。[arXiv:2310.12333](https://arxiv.org/abs/2310.12333) · [全文](https://arxiv.org/pdf/2310.12333)

论文第 2–3 节把收益写成高斯残差与单个隐截断因子之和。均值先验和观点误差为高斯，纳入观点后，收益的后验预测仍属隐截断偏正态。论文沿用 Simaan 的方差分解，在指定组合收益和非对称因子敞口的条件下最小化高斯残差方差。第 4 节以 2004 年 12 月至 2022 年 11 月的 13 只美国个股月度对数收益为例，用全样本估计参数，结合四条人工观点绘制一期有效前沿。预印本未注明报价供应商。期刊版的数据和代码均标为可向作者索取。[期刊版](https://link.springer.com/article/10.1007/s11579-025-00387-1)

本研究保留零截断阈值和单个半正态因子。用过去 252 个交易日的 ETF 相对 BIL 日收益估计协方差，并向对角线收缩。把中心化收益白化，求三阶矩张量主方向，对该方向的三阶矩作收缩和幅度约束，估计半正态因子载荷。以事先固定的大类资产权重替代历史市值权重，将风险厌恶系数设为论文的 2.5，反推出均衡超额收益。观点是各 ETF 过去 252 个交易日相对 BIL 的复合收益折算的日收益。各观点误差独立，其方差与滚动偏正态离散矩阵的对角元成比例。均值先验的尺度系数沿用论文的 0.025。

用 Black–Litterman 更新期望收益的均值与协方差。后验均值的不确定性加入高斯残差，半正态因子及其载荷继续决定收益的三阶中心矩。组合每月求解一个仅做多、充分投资、单只 ETF 目标权重上限 40% 的问题，权衡期望超额收益、总预测方差和负向三阶矩。负向三阶矩以固定参考组合的日波动率立方为单位。这里用滚动矩估计代替论文的最大似然估计，并用单一效用函数取代固定目标收益与固定因子敞口的前沿扫描。

## 开源同类实现

论文专属公开代码为 `none found`。查阅 arXiv 全文、期刊代码声明，并检索 `"2310.12333" GitHub code replication`、`"Black-Litterman Asset Allocation under Hidden Truncation Distribution" code replication GitHub supplement`、`Black Litterman Python PyPI PyPortfolioOpt mean variance skewness Riskfolio-Lib tutorial notebook` 及 `Black Litterman momentum QuantConnect notebook Quantopian`。

- **PyPortfolioOpt（MIT）**。阅读 `black_litterman.py` 中的均衡收益、观点方差及后验均值和协方差实现。参考按观点组合风险设定对角误差矩阵的做法。本策略使用固定跨资产锚和价格动量观点，另保留半正态因子，并逐月滚动执行。[源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/black_litterman.py) · [文档](https://pyportfolioopt.readthedocs.io/en/latest/BlackLitterman.html) · [PyPI](https://pypi.org/project/pyportfolioopt/) · [许可证](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE)
- **Riskfolio-Lib（BSD-3-Clause）**。阅读教程 57 中的历史矩估计和高阶矩优化。该教程用个股历史样本比较均值方差和均值方差偏度峰度组合。本策略依据隐截断因子构造条件三阶矩，使用 BL 后验和 SciPy，仅惩罚负向三阶矩，逐月更新并模拟成交。[教程](https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/Tutorial%2057%20-%20Mean%20Variance%20Skewness%20Kurtosis%20Optimization.ipynb) · [PyPI](https://pypi.org/project/riskfolio-lib/) · [许可证](https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt)
- **QuantConnect LEAN**。查阅其股票组合构建文档中把阿尔法信号转为经典 BL 观点的接口。本研究直接从 ETF 历史收盘数据形成观点，用本地模拟器处理信号延迟和费用。[文档](https://www.quantconnect.com/docs/v2/writing-algorithms/algorithm-framework/portfolio-construction/supported-models)

以上项目仅作方法参考。本目录代码独立编写，并用公开数据重新运行。

## 数据、样本与成交

- 行情来自 yfinance 的免费日线与分配事件，缓存于 `data_cache/`。组合包含 SPY、EFA、IEF、TLT、GLD、DBC、VNQ，覆盖美股、发达市场海外股票、中长期美债、黄金、商品期货和美国房地产。BIL 供计算超额收益和超额夏普使用，SPY 为买入持有基准。[yfinance 下载接口](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 行情从 2008-01-02 开始预热。样本内为 2010-01-04 至 2023-12-29，样本外为 2024-01-02 至 2025-12-31。样本外承接样本内末日组合。日期与参数在运行前固定。
- 默认每月首个交易日开盘再平衡，使用上一交易日收盘后已知的数据。先按开盘因子给旧头寸估值，再用目标权重和开盘市值计算买卖金额。每笔买卖扣 2 基点交易成本与 3 基点滑点，成交前为两者预留现金，模拟现金保持非负。SPY 仅在起始日开盘建仓，同样计成本和滑点。
- `auto_adjust=False, actions=True`。开盘和收盘沿用 Yahoo 的拆分调整口径。现金分红与资本利得分配只在除息日计入旧头寸，按该日开盘价隐含再投资。隔夜总回报因子为 `(本日开盘 + 本日每份分配) / 上日收盘`，日内因子为 `本日收盘 / 本日开盘`。该口径近似除息日再投资，未追踪实际到账日期。对信号和开盘买卖使用价格比值。
- 各期波动率、夏普和买卖总额口径的换手率按每年 252 个交易日折算。`sharpe_excess` 对齐 BIL 收益并使用超额收益本身的波动率。`n_trades` 统计实际金额变化的单标的成交次数。回撤以所在区间的初值为起点。

## 稳健性与前视自查

`PARAM_COMBOS_TRIED: 7`。一组固定默认配置，六组独立的样本内检验。观点误差的方差倍数取 0.75 和 1.25，负向三阶矩惩罚系数取 0.075 和 0.125，另检验去除隐截断因子的高斯模型和成本滑点同时翻倍。各组数值由 `ROBUSTNESS` 输出，正式 `RESULTS_JSON` 始终来自默认配置。

- **信号滞后**。按照交易日索引获取信号窗口，成交日在信号日之后。下一开盘使用前收盘、开盘价及当日除息信息。将一个成交日的收盘价统一上调后重跑，开盘因子、目标权重、换手、成交笔数和剩余现金均保持一致。
- **数据发布时间**。价格数据在相应交易日收盘后进入信号。分配事件在除息日进入总回报，除息当日新建头寸不获得该次分配。Yahoo 快照记录除息日及金额，分配时点以除息惯例为准，未逐条核对公告时间。[除息日期及公告规则](https://www.finra.org/rules-guidance/rulebooks/finra-rules/11140)
- **拆分和调整**。对测试日之前的报价和每份分配按标的分别缩放，隔夜和日内因子均保持一致。脚本也检查 Yahoo 标注的拆分日期是否存在异常报价跳变。本次快照的 BIL 在 2017-11-30 有反向拆分，开收盘报价保持连续。避免以绝对复权价格、未来价格或未来分配构造信号。
- **样本内外分离**。使用截断至样本内末日的输入运行敏感性检查。默认配置独立运行所得的样本内逐日结果与全期前缀一致。样本外按相同规则逐步更新，无全样本拟合。样本外按时间划分，属于历史回测。

## 风险与复现

固定选择了当前仍存续且历史较长的基金，存在存续与覆盖偏差。近一年动量可能反转。三阶矩对少数极端日和所用窗口较敏感，单因子偏正态难以表达多个独立尾部来源。债券面临久期风险，DBC 受期货展期影响，市场压力下股票与债券可同步下跌。Yahoo 历史价格与分配可能修订。本模拟使用分数份额和线性成本，未模拟开盘深度、税费及分配到账时间。

在本目录运行以下命令。首次运行下载行情，随后复用原数据快照。末行输出 `RESULTS_JSON`。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

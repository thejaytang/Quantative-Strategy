# 634 · 事前及情景条件下的信息价值

## 来源和研究思路

Tom Pohlschmidt、Shihao Zhu（2026），**Ex Ante and Scenario-Conditional Value of Information in Dynamic Portfolio Choice**。 [arXiv:2610.14821](https://arxiv.org/abs/2610.14821) · [全文](https://arxiv.org/html/2610.14821)

论文第 2–4 节在有限期限内对一只漂移未知、波动率已知的股票和无风险资产使用高斯先验和 CARA 终端效用。固定信念者、价格观察者和处理独立带噪信号的投资者共享初始先验。价格和辅助信号分别贡献精度，后验不确定性压低风险头寸。在给定真实漂移情景下，保持事前选定的策略与过滤规则，学习可缩小初始头寸误差，持续修订信念也会引入头寸波动。论文推导出，剩余期限足够短且初始漂移均值误差的平方小于后验方差的一半时，价格学习的情景价值为负。第 5 节以 R 计算五年期示例和参数比较静态，采用模型设定中的漂移、波动率和利率。论文没有行情数据、真实市场样本或历史估计区间。作者在第 6 节将交易摩擦与信息处理成本列为后续研究问题。

本研究将论文的精度加总写成月频配置中的离散高斯更新。用论文示例的年化风险溢价 4% 和漂移标准差 30% 设各风险资产的独立先验。每月以截至信号时点最近 60 个交易日的 ETF 对 BIL 的对数超额收益，同时估计观测噪声协方差并更新漂移。用早期历史数据的岭回归将核心通胀同比和联邦基金利率映射至下一个调仓区间的超额收益，按历史预测残差协方差和 Shannon 启发的月度精度上限作第二次更新。调仓以月度预测协方差惩罚漂移不确定性，使用带单品种上限的纯多头均值–方差优化，剩余权重分配给 BIL。固定信念和纯价格更新均在样本内单独运行，用于比较信息来源。

跨资产相关性、宏观回归、月度调仓、长仓约束和成交摩擦是本研究的工程设定。连续时间 CARA 最优解、Tsallis 信息技术、真实漂移条件下的确定性等价和理论落后概率没有进行实证复现。

## 开源同类实现

- 原论文第 5 节说明 R 数值代码可向作者索取。公开的原论文代码或直接复现包为 none found。检索了 `2610.14821 code replication R Pohlschmidt Zhu GitHub GitLab Quantopian`、完整论文标题与作者，以及下列相关实现。 [论文第 5 节](https://arxiv.org/html/2610.14821#S5)
- Kalman-Filter-ETF 的 `kalman_filterm.py` 从 QQQ 对数价格推断价格水平和速度，按整个示例区间估计测量方差。参考了用新观测更新隐变量的思路。这里对多资产日超额收益做窗口内更新，加入带时点约束的宏观观测。该仓库未发现许可证，代码独立编写。 [GitHub 源码](https://github.com/schumeenzo/Kalman-Filter-ETF/blob/main/kalman_filterm.py)
- PyPortfolioOpt 的 `black_litterman.py` 用先验和带协方差的观点估计后验收益与风险，使用线性方程求解。参考了按观点误差衡量信号可信度和保留漂移不确定性的思路。这里使用滚动收益似然和冻结的宏观回归，并使用有约束的二次优化。MIT 许可，未复制代码。 [GitHub 源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/black_litterman.py) · [许可证](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- QuantConnect 的研究笔记演示了卡尔曼滤波逐条更新价差。FilterPy 的 PyPI 页面提供递归滤波参考。此处使用收益漂移的共轭批量更新，它与同一窗口中固定状态、固定观测协方差的逐条滤波等价。没有复制这两个项目的代码。 [QuantConnect 笔记](https://www.quantconnect.com/docs/v2/research-environment/applying-research/kalman-filters-and-stat-arb) · [FilterPy](https://pypi.org/project/filterpy/)
- AI Quant Forge 发布了同篇论文的美股价格学习实验说明。该说明公开了规则摘要，未找到其源代码，文中也披露了开盘执行设定与收盘记录之间的差异。这里独立运行相同成交口径下的 ETF 对照，调仓估值和成交均使用开盘价，没有采用该实验的代码或回报。 [研究说明](https://aiquantforge.com/articles/ex-ante-and-scenario-conditional-value-of-information-in-dynamic-portfolio-choic)

## 数据与样本

- 价格使用 yfinance 的 `auto_adjust=True` 日开盘及收盘价。SPY、EFA、IEF、GLD、DBC、BIL 分别代表美股、发达市场股票、美国中期国债、黄金、大宗商品和短期国库券。SPY 买入持有是基准。BIL 日总回报用于计算超额 Sharpe。 [yfinance 历史行情说明](https://ranaroussi.github.io/yfinance/reference/api/yfinance.Ticker.history.html)
- 核心通胀取 FRED `CPILFESL` 同比，政策利率取 `FEDFUNDS` 月均。信号只采用月首前至少两个日历日的 ALFRED 历史版本中已出现的月度观测，同比两端使用同一历史版本。FRED 当前版 CSV 仅用于报告历史值和当前值的差异。数据与下载时间保存在 `./data_cache/`。 [核心 CPI](https://fred.stlouisfed.org/series/CPILFESL) · [联邦基金利率](https://fred.stlouisfed.org/series/FEDFUNDS) · [ALFRED 版本说明](https://alfred.stlouisfed.org/help/downloaddata)
- 从 2007-06-01 起取价格用于预热与拟合。宏观回归的调仓起点和收益标签终点均须在 2012-12-31 前或当日，其后系数、标准化参数及残差协方差冻结。计分从 2013-01-02 至 2025-12-31。样本内至 2019-12-31，样本外从 2020-01-02 开始，仓位连续跨越分界。滚动价格更新继续按当时可见的数据运行。
- 固定 ETF 池采用事后可辨识的代表性产品，均要求预热期间已有价格。样本没有覆盖已清算基金或逐日可得的历史 ETF 池，仍有选池与幸存者偏差。

## 成交与前视自检

- **信号与成交。** 每月首个交易日收盘形成权重，下一交易日开盘用旧仓按开盘价估值后确定成交数量。之后才用当日收盘计算损益。每边按成交参考金额扣 5 bps 成本和 5 bps 滑点。调仓目标按扣除摩擦后的总市值计算，现金保持非负。用可分割的复权总回报份额建模，SPY 基准在计分首日开盘买入并扣同样的入场摩擦。换手率为各次买卖金额合计占当日调仓前开盘市值的比例之和，笔数按发生买卖的 ETF 计。
- **数据发布时间。** 按 ALFRED 历史版本日期截断，并检查观测所在月份已结束。信号月首至版本日期有额外的日历日缓冲。当前版数值不输入信号或拟合。
- **拆分与分红。** 开盘与收盘使用一致的总回报复权。信号、隔夜估值及日内损益只用相邻可见价格的比率；未来分红或拆分造成的共同历史缩放会在比率中抵消。模拟使用总回报份额，不能解读为历史券商成交股数或逐笔分红现金流。
- **样本划分。** 先固定默认参数。宏观拟合仅使用已结束的早期标签，敏感性运行使用截止样本内的价格和宏观数据。样本外仅运行默认配置与基准。

自检时改变成交日收盘价，确认该日开盘权重与成交量口径不变。对样本内开收盘价按品种施加统一缩放，拟合、权重与收益保持一致。截断样本外数据后，样本内权重与日结果也保持一致。另逐次检查了默认调仓的现金非负与资金守恒。

## 稳健性与风险

`PARAM_COMBOS_TRIED: 6` 包含一组默认配置和五组只在样本内运行的对照。两个窗口为 45 日与 75 日，另比较纯价格更新、固定信念和双倍摩擦。固定信念保留初始漂移均值与方差，仍按相同窗口更新市场风险协方差。SPY 基准没有参数搜索。

滚动漂移估计会受短期趋势和异常点影响，收益噪声可能厚尾或随状态变化。政策利率和通胀是预测代理，宏观观点误差可能与价格噪声相关。较短的宏观校准区间使系数易受危机与低利率环境影响。BIL 也有价格风险；ETF 费用与跟踪偏差包含在历史收益中，模拟忽略容量、税费和开盘撮合的不确定性。数据供应商的历史行情更正、事后选池与交易日历差异仍会影响可复现性。

## 运行

在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。输出样本内、样本外、全区间和基准指标，另打印样本内稳健性对照。研究状态为已回测，待审查。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

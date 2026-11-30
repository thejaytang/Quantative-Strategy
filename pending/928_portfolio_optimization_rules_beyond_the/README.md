# 928_ portfolio_optimization_rules_beyond_the

已回测，待审（新策略）。仅供研究。每月对美国行业 ETF 做纯多头配置，将样本收益、行业间协方差、收益偏度及均值估计误差纳入同一个优化目标。

## 原始研究与实现

Portfolio Optimization Rules beyond the Mean-Variance Approach，Maxime Markov, Vladimir Markov，2023，arXiv v2，CC BY 4.0。[论文](https://arxiv.org/abs/2305.08530)

原论文使用 2002-01-01 至 2022-12-31 的 38 条股票指数序列，包含多个地区和标普 500 行业指数。作者用 PyMC3 对日、周和月收益的非对称拉普拉斯分布（ALD）做 MCMC 拟合，发现偏度随收益取样频率变化。第 5 节与第 6.3 节推导多元 ALD 的常数绝对风险厌恶效用和最差情景权重。论文的实证部分聚焦分布拟合和协方差结构示例，未提供与本策略对应的滚动成交回测。[论文](https://arxiv.org/abs/2305.08530)

实现采用式 (54) 的目标。在以下公式中，`w` 是非负且总和为 1 的权重，`μ₀` 是 ALD 位置参数，`u` 是不对称参数，`Σ` 是潜在高斯成分的协方差。优化器取满足对数定义域的权重，用辅助变量对最大权重施加惩罚。

```text
最大化 μ₀ᵀw − c·max(w) + log(1 − a²·wᵀΣw/2 + a·uᵀw)/a
```

- 每次使用截至信号日收盘的 252 个交易日的日收益，按前三阶矩估计 ALD。对无条件样本协方差 `C` 做 10% 对角收缩。样本偏度经 `3d − d³` 反解为标准化不对称参数，必要时统一缩小 `u`，使 `uᵀC⁻¹u ≤ 0.95`。因此 `Σ = C − uuᵀ` 保持正定。位置参数为样本均值减去 `u`。
- 以各行业样本方差的平均值估计一个共同的均值标准误差。根据式 (47)–(49)，将独立标准正态的期望最大值乘以该标准误差，再乘以不确定性系数，得到惩罚 `c`。风险厌恶系数 `a = 5`，不确定性系数为 `1`，均为本实现预设。使用 SciPy SLSQP 求解。论文式 (52) 的等权到最小方差过渡来自高斯、弱均值的特例，本实现采用含位置和不对称参数的式 (54)。[论文](https://arxiv.org/abs/2305.08530)

## 开源同类实现

在 GitHub、论文配套链接、教程和复现包、QuantConnect／Quantopian 风格笔记本以及 PyPI 检索。原论文复现代码为 none found。主要检索词包括 `"2305.08530" "github" portfolio Markov replication code`、`"Portfolio Optimization Rules beyond the Mean-Variance Approach" code tutorial replication QuantConnect Quantopian` 和 `PyPI Riskfolio-Lib skfolio worst case mean uncertainty portfolio`。

- Riskfolio-Lib（BSD-3-Clause）。阅读了 `Portfolio.wc_optimization` 的实现，其箱形或椭球集合可分别建模均值与协方差不确定性。借鉴了将收益估计误差作为独立目标项的做法。本策略采用原论文的最大单项权重惩罚，并用多元 ALD 效用处理收益风险，保留对角收缩后的单个协方差估计。[源码](https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py) [许可证](https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt) [PyPI](https://pypi.org/project/riskfolio-lib/)
- skfolio（BSD-3-Clause）。阅读了均值不确定性教程及凸优化器接口。教程以椭球惩罚和 CVaR 约束建模，在训练数据上用滚动时间切分搜索参数。本策略借鉴了估计过程和时间切分的组织方式，使用独立正态误差的期望极值和 ALD 效用，参数预设，所有敏感性检查只在样本内运行。[教程](https://skfolio.org/auto_examples/mean_risk/plot_9_uncertainty_set.html) [源码](https://github.com/skfolio/skfolio/blob/main/src/skfolio/optimization/convex/_base.py) [许可证](https://github.com/skfolio/skfolio/blob/main/LICENSE) [PyPI](https://pypi.org/project/skfolio/)

代码独立编写。参考项目及论文中的历史数据、模型权重和回报均未用于回测。

## 数据与回测设置

- 数据来自 Yahoo Finance，使用 yfinance（Apache-2.0）公共日线和公司行动接口。固定投资池为 XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY，均以美元计价。BIL 的日总收益只用于计算超额夏普。比较基准为同一资产池的月度等权组合，使用相同成交与成本规则。[Yahoo Finance](https://finance.yahoo.com/) [yfinance 参数](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html) [软件许可证](https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt)
- 行情从 2007-06-01 开始，用于滚动预热。回测覆盖 2008-07-01 至 2025-12-31，样本内截至 2016-12-30，样本外从 2017-01-03 开始。样本外延续样本内最后的持仓与滚动历史。
- 每月第一个交易日收盘后计算目标权重，下一个交易日开盘按当时价格和可用现金确定份额并成交。佣金和滑点分别为每笔买卖名义金额的 5 个基点。先扣除卖出费用，再按实际资金同比缩小买单，现金下限为零。
- 使用 `auto_adjust=False` 获取 Yahoo 已做拆分调整的开盘和收盘价，统一用拆分调整单位表达份额和金额。日总收益以当日收盘价加除息日现金分派计算。持仓在除息日确认应收，以 30 个交易日的固定滞后计入可用现金。现金不计息。成交及估值采用独立的开盘和收盘报价。[Yahoo 调整口径](https://stage.help.yahoo.com/kb/SLN28256.html)
- `data_cache/` 保存 yfinance 返回的完整原始表，保留字段、行及数值的 CSV 序列化，首行为 UTC 抓取时间。yfinance 接口返回数据表，CSV 是该表的快照。程序优先使用本地快照。
- 年化以 252 个交易日为基准，换手率为买卖名义额之和除以成交前可用组合价值后的年化值。交易计数按单个 ETF 的一次买入或卖出计算。最大回撤以每段期初价值为起点。

在当前目录执行以下命令。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视自查

- `PARAM_COMBOS_TRIED: 6`，含默认方案。样本内分别单独改动风险厌恶系数至 3、7，不确定性系数至 0.75、1.25，并执行佣金和滑点各 15 个基点的压力情景。默认配置按预设报告，各变体均未计算样本外指标。
- **信号与成交时点**。信号计算窗口截至当日收盘。成交日开盘规模仅依赖已经排定的权重、当时的开盘价、已有仓位和可用资金。成交日收盘只用于日终估值，以及该日恰为信号日时计算下一笔信号。月度触发只依赖当前与前一个交易日的日期。
- **数据可得性**。模型输入为上市 ETF 的已收盘价格和当日除息事件，不含财报、基本面或宏观发布日期数据。除息资格依据前一收盘持仓，分派在固定滞后后才可支付买入。BIL 只进入同日事后绩效计算。
- **拆分与价格调整**。执行使用供应商拆分调整后的价格和相同基准的份额，避免再次乘拆分比例。统一的单位缩放在收益和成交名义额中抵消。现金分派单独入账，未使用包含后续现金调整的 `Adj Close`。
- **样本隔离**。官方模型只在每次信号时滚动估计，窗口中没有未来样本。变体循环到样本内截止日为止。样本外运行预设规则，选型和回测窗口均属回溯研究。

## 已知缺陷与局限

- 无独立非作者审查
- 事后固定九只持续存续且历史完整的行业 ETF，有资产池选择和幸存者偏差。行业定义和基金跟踪范围在样本中发生变化，且行业轮动仍暴露于美国股票系统性风险。
- 事后划分的单段样本外缺少前瞻记录和独立市场的复现。敏感性只覆盖少量单因素变动。
- 本回测采用公开 ETF 和日频矩估计。论文覆盖的跨国指数、PyMC3 的多频 MCMC 拟合、按熵选择权重折中的方法、平均情景边缘化、图结构精度矩阵和微观随机漂移／对数正态长期模型均未复现。ALD 的共享混合变量、有限样本偏度和同方差独立均值误差均是简化。波动聚集、尾部联动及估计误差可能使优化权重不稳定，最大权重惩罚仍允许行业集中。[论文](https://arxiv.org/abs/2305.08530)
- 开盘价同时用于计算模拟成交份额与撮合。模型使用分数份额、同步成交、即时复用卖出所得、固定比例成本及滑点，未模拟实盘委托、集合竞价排队、流动性冲击、结算限制或税费。现金分派的固定入款滞后近似实际付款日，模型中的 BIL 也含基金费用和价格噪声。
- Yahoo 历史报价和公司行动可在事后更正，快照不含历史版本。交易日来自行情行索引，所有标的同日缺失时无法单独发现该缺口。2016 年 XLF 实物分派 XLRE 的事件在 Yahoo 用拆分等效口径处理，回测延续其调整后 XLF 序列，未单列收到的 XLRE 份额、处置收益或税费。[基金招募文件补充公告](https://www.sec.gov/Archives/edgar/data/1064641/000119312516719418/R2.htm)


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

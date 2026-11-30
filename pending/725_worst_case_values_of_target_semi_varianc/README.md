# 725 最坏情形目标半方差配置

用目标收益以下的平方缺口衡量下行风险。每月用历史 ETF 收益估计均值和协方差，在具有这些矩且关于均值对称的联合收益分布中，求出组合下行风险的最坏值。优化选择使最坏值最小的配置，同时要求预测日均收益至少达到同一窗口内的等权预测日均收益，以限制单纯追求低波动带来的收益让步。

## 论文与复现范围

Worst-case values of target semi-variances with applications to robust portfolio selection，Jun Cai、Zhanyi Jiao、Tiantian Mao，2024。采用 C283 指向的 arXiv 预印本。 [论文](https://arxiv.org/abs/2410.01732) · [预印本全文](https://arxiv.org/html/2410.01732v2)

预印本第 6 节用标普 500 四个行业各三只大市值股票，样本为 2019 年初至 2023 年初，按收盘价计算日损失并逐日滚动。正文初始拟合写为 252 个交易日，随后写为 755 个交易日，但两处均以 2020 年 1 月开始计算；初次样本外损失的文字日期写成 2021 年 1 月 3 日。这些日期与窗口描述有歧义。固定大市值名单和较短样本也限制了实证结论的适用范围。 [预印本第 6 节](https://arxiv.org/html/2410.01732v2#S6)

本策略采用定理 3.1 的三段闭式风险函数和第 5.1 节的均值约束思路。设 `g` 为日目标收益减去组合样本日均收益，`s` 为组合日波动率。当 `g ≤ 0` 时风险为 `s²/2`，当 `0 < g < s` 时为 `(g+s)²/2`，当 `g ≥ s` 时为 `s²+g²`。沿用论文的日目标收益 0.30% 和初始窗口长度 252 个交易日。这里全程采用固定长度滚动、月度执行、只做多、单只权重上限 30%，协方差向自身对角线收缩 10%。预期收益下限采用滚动等权均值，以保证当月存在可行组合。实现范围为均值与协方差已给定的对称分布集合。论文的期望超额收益约束（EEP-TSV 和 EEP-TSV-S）及非负损失集合留在复现范围之外。 [定理 3.1](https://arxiv.org/html/2410.01732v2#S3.Thmtheorem1) · [组合模型](https://arxiv.org/html/2410.01732v2#S5.SS1)

## 开源同类实现

- **PyPortfolioOpt（MIT）**。阅读 `EfficientSemivariance.min_semivariance`，它用松弛变量对历史组合收益相对目标的平方缺口直接优化。借鉴了按组合而非逐只资产计算下行风险的建模方式。本策略用对称矩集合的最坏值替换经验样本目标，通过 SciPy 求解有权重上限的配置。 [源码与文档](https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/efficient_frontier/efficient_semivariance.html) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- **Riskfolio-Lib（BSD-3-Clause）**。阅读 `Portfolio.wc_optimization`，它以盒形或椭球集合对均值及协方差的估计误差做最坏情形优化。借此区分两类不确定性。本策略在每个窗口固定估计矩，对具有这些矩的联合分布取最坏值，风险对象是目标半方差。 [源码与文档](https://riskfolio-lib.readthedocs.io/en/latest/_modules/Portfolio.html) · [PyPI](https://pypi.org/project/Riskfolio-Lib/)
- **QuantConnect Alpha Streams 笔记本**。参考只用已结束窗口做月度滚动的流程。该例优化策略曲线的 Sortino 比率，本策略优化 ETF 组合的最坏情形半方差，并单独模拟滞后一日的开盘成交。 [教程](https://www.quantconnect.com/research/15928/sortino-portfolio-optimization-with-alpha-streams-algorithms/) · [笔记本讨论](https://www.quantconnect.com/forum/discussion/11373/alpha-streams-portfolio-optimization-notebook/)
- 论文的作者代码或复现包 **none found**。查阅作者发表列表，并搜索 `"Worst-case values of target semi-variances" github code replication package Cai Jiao Mao`、`2410.01732 EEP-TSV-S replication supplementary code`、`"Worst-case values of target semi-variances" Mendeley Data`。同类实现检索涵盖 GitHub、PyPI 和 QuantConnect/Quantopian 笔记本。实现独立编写，仅参考上述方法和流程。 [作者发表列表](https://zhanyij.github.io/publications/)

## 数据与成交模型

- **资产范围**为美国上市的股票、国债、黄金、商品及房地产 ETF，列表在 `config.yaml`。使用 Yahoo Finance 的免费 yfinance 日线及分配事件，数据在 `data_cache/` 按标的和请求日期保存，运行报告实际抓取时间。SPY 以相同初次成交规则买入并持有至期末。BIL 的日总收益只用于计算超额 Sharpe。
- **样本**使用 2008 年 1 月开始的数据预热。样本内为 2010-01-04 至 2019-12-31，样本外为 2020-01-02 至 2025-12-31，时间按美国交易日。样本外作为历史留出段，其中部分时间早于论文公开。
- **信号和执行**使用月末最后一个交易日收盘及之前的 252 个日收益。默认滞后一交易日，在下一月首个交易日开盘按开盘估值调仓。开盘前的变动归旧配置，开盘后的变动归新配置。每笔买卖按成交名义金额扣除 2 bp 费用和 3 bp 滑点。用开盘组合价值解出扣费后可投入金额，检查现金余额。允许零碎份额，未配置现金收益，期末以收盘估值。
- **复权**使用 Yahoo 已拆股调整的开盘、收盘，以及现金与资本利得分配事件。除息日把上日收盘价减去每份分配金额作为计算基准，分别与当日开盘、收盘做比。此总收益口径把分配计入原持有者的开盘前收益，模拟再投资，简化实际派付延迟和税费。历史拆股比例中的公共缩放在相邻价格比中抵消。开盘规模计算只读取开盘和此前收盘及除息事件。
- **统计口径**按每年 252 个交易日计算年化指标。换手为双向成交额除以开盘组合价值后年化，成交数按发生非微量变动的 ETF 逐笔计数，包括初次买入。样本外延续样本内末日配置和组合价值。各分段的回撤独立计算，段首以此前价值为基准。

## 稳健性与前视自查

- `PARAM_COMBOS_TRIED` 为 7。默认规格一组。样本内单独检查窗口 210 和 294 个交易日、日目标收益 0.25% 和 0.35%、相同约束下的最小方差目标、费用与滑点翻倍。每个试验仅改变一个设定。样本内对照沿用固定默认规格，正式输出使用配置中的原始参数。
- **信号滞后**。滚动窗口截止于月末信号日收盘，开盘调仓至少滞后一个交易日。成交量由开盘价格和开盘组合价值决定，日内收盘仅用于随后估值。
- **数据发布时间**。信号使用当时已经结束的日线，以及截至该日的除息事件。开盘的分配调整只涉及当日已生效的公开除息事件。BIL 当日收益仅作为期后评价参照。未使用延迟发布的宏观数据或财报。
- **拆股和分配**。信号及估值使用相邻日价格比与对应日除息事件，禁用 yfinance 的事后价格修复。价格数据属于当前供应商历史快照，仍可能受供应商更正影响。
- **样本内外**。每个敏感性和替代模型均在样本内截止日结束。正式回测从预热期开始滚动估计，每笔成交只使用过去窗口。脚本逐日对照独立样本内计算与全样本运行的同一前缀。

## 风险

对称假设可能低估偏斜、跳跃及极端行情的风险。滚动估计的均值与相关性会随市场环境变化，收缩只能缓解估计误差。长久期国债、股票或商品的相关性在压力期可能上升。ETF 名单是事后固定的长期存续基金，样本只覆盖这组基金与历史市场，仍有幸存者偏差和选择偏差。开盘成交模型简化了买卖价差、开盘容量、撮合延迟、税费和实际分配再投资。

在策略目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。首次执行需访问 Yahoo Finance，后续可使用本地缓存。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

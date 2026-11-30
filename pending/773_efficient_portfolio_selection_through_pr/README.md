# 773 · 行业 ETF 的两阶段偏好聚合

研究用途。状态为已回测，待审查。

## 论文与策略

- 题名为 *Efficient Portfolio Selection through Preference Aggregation with Quicksort and the Bradley--Terry Model*。
- 作者为 Yurun Ge, Lucas Böttcher, Tom Chou, Maria R. D'Orsogna。年份为 2025。 [arXiv](https://arxiv.org/abs/2504.16093)

原论文研究如何在项目成本相同、评估者能力各异的情况下，从一组项目中选出固定数量的项目。第 6 节使用蒙特卡洛模拟，主设定为 30 个项目、3 位评估者、选 15 个项目。项目类型在区间内均匀分布，真实价值预先固定，评估误差的方差取决于项目类型与评估者专长的距离。论文比较六种方法，以入选项目的真实价值之和衡量表现。实证限制包括项目成本同质、只用一类项目类型分布和一组真实价值，以及比较图的抽样方式可能改变排序。论文未使用证券行情。 [论文全文，第 3–7 节](https://arxiv.org/html/2504.16093v1)

本策略把行业 ETF 当作项目，将三个价格指标视作评估者。每月末分别计算跳过最近 21 个交易日的 126 日平均对数收益、252 日相对 BIL 的日收益夏普比率，以及 126 日日总收益波动率的相反数。各指标按 21 个交易日分块，同步删去一块做 jackknife，以估计两个行业指标差值的标准误。这样允许同一时间段内行业收益相关。按论文式 (8) 的思路，用正态分布函数把差值除以标准误后的结果转换成软偏好，概率限制在 0.01 至 0.99，三个指标等权平均。分数只描述历史指标之间的相对偏好。

默认采用论文第 5.3 节方法 (f) 的两阶段结构。以平均偏好超过 0.5 为比较规则，用确定性快速排序得到初始序列，再只对该序列首尾相连的邻接边做 Bradley–Terry 拟合。用 SciPy 最小化软标签的负对数似然，固定一个对数强度为零以识别其余参数。取强度最高的三个行业等权做多。论文用 Newman 迭代，项目类型、评估者专长和主观误差模型在这里由可观测价格指标和分块标准误替代。行业数量、窗口和持有数量是这一市场应用事先固定的研究设定。

## 开源同类实现

- **choix**（MIT）。阅读了 `PairwiseFcts` 和 `opt_pairwise` 的目标函数、解析梯度和优化接口。参考其用对数强度求解 Bradley–Terry 的思路。它从离散胜负记录出发，本策略直接拟合环上每条边的分数型概率，固定一个强度并提供向量化梯度。未复制源码。 [GitHub 实现](https://raw.githubusercontent.com/lucasmaystre/choix/master/choix/opt.py) · [许可证](https://raw.githubusercontent.com/lucasmaystre/choix/master/LICENSE) · [PyPI](https://pypi.org/project/choix/)
- **Quantopian《Ranking Universes by Factors》**。阅读了将逐日可得因子转换为横截面排序的示例。其示例直接组合因子分数，本策略依照论文先比较成对概率，再从环图估计强度。该笔记本的复用许可未明确，未复制源码。成交时点与数量计算由本策略实现。 [GitHub 笔记本](https://github.com/quantopian/research_public/blob/master/notebooks/lectures/Ranking_Universes_by_Factors/notebook.ipynb) · [可读版本](https://notebook.community/quantopian/research_public/notebooks/lectures/Ranking_Universes_by_Factors/notebook)
- 原文代码、补充材料和独立复现包检索结果为 **none found**。检索词包括 `"2504.16093" github replication code`、`"Efficient portfolio selection through preference aggregation" code GitHub Zenodo supplement`、`Bradley Terry portfolio ranking sector ETF Quicksort replication QuantConnect Quantopian GitHub code` 和 `PyPI Bradley Terry pairwise choix`。

## 数据与执行

- 使用 yfinance 的美国 ETF 日开收盘价、现金分配及拆分记录，快照缓存于 `data_cache/`。资产池固定为原有九只 Select Sector SPDR，美国监管文件在样本开始前已列出这九只基金。使用 SPY 买入持有作基准，使用 BIL 总收益计算超额夏普。 [2011 年基金年报](https://www.sec.gov/Archives/edgar/data/1064641/000095012311101705/b89324a1nvcsr.htm) · [yfinance 行情接口](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html)
- 行情预热从 2010 年开始。回测为 2012 年初至 2025 年末。样本内截至 2019 年末，样本外从 2020 年初开始。正式回测跨分割日连续持有，仓位与回看历史自然延续。因论文发表于 2025 年，时间切分属于回溯研究。
- 行情采用 `auto_adjust=False`。Yahoo 的开收盘价已按拆分统一口径。使用当天开盘价，把除息日现金分配按同一 ETF 开盘再投资的假设逐日前向计入总收益。开盘复权因子只依赖截至该开盘的分配及开盘价。拆分对早期价格和按同一份额口径计量的分配做相同比例换算，比例在归一化中抵消。分配按除息日计入的假设忽略了实际到账与再投资之间的时间差。
- 月末收盘后才生成选券信号。默认滞后一个交易日，于下一交易日开盘重配。份额只由当日开盘价、开盘组合价值和预留费用确定，收盘价只用于生成以后信号和当日收盘估值。每笔买卖收取成交金额的 5 bps 成本与 5 bps 滑点。模拟使用可分割总收益单位，卖出后再使用扣费后的可用资金买入，现金无利息、无融资。SPY 同样支付建仓的单边成本与滑点。

## 前视自检与稳健性

- **信号滞后**。排序窗口截至信号日收盘，月度日程只用交易日日期。每次执行均在信号日之后，数量计算只读开盘估值。
- **数据可得时点**。无财报或宏观发布序列。行业和 BIL 收益仅使用计算时已结束交易日的行情。分配按已公告的除息事件在开盘处理，数据商历史行情与公司行动可能有追溯修订。
- **拆分与复权**。使用同一拆分口径归一化的开收盘价和分配。逐日前向累计分配再投资因子，开盘因子排除当天收盘价和未来分配。
- **样本隔离**。正式方案在查看结果前固定。每月只用当时历史重估潜在强度。替代值只运行样本内，不参与正式参数选择。
- 共运行 6 种设定。含正式设定、动量窗口 105 日和 147 日、持有数量 2 只和 4 只，以及将比较图改为全配对的 Bradley–Terry 替代方案。全配对检验快速排序和环抽样是否影响结论。输出的 `ROBUSTNESS` 区块只报样本内结果。

复跑自检覆盖了样本内外的成交日收盘价扰动、样本外数据截断，以及按拆分比例同步缩放价格与分配。成交数量、样本内逐日结果和归一化价格分别保持一致。各次开盘重配后的现金均非负。

## 风险与复跑

历史基金名单避免了按今天的股票指数成分回填，但固定在单一基金家族仍有选择偏差，行业划分和 ETF 的股票构成也会变化。组合集中于少数美国行业，可能遭遇较大回撤、行业相关性上升、跳空和较高实际交易成本。三个因子共用价格历史，信号并非独立。环图排序受快速排序比较顺序影响，分块标准误对块长和市场状态敏感。日线开盘成交与分配再投资是研究近似。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

输出含样本内、样本外、全样本及 SPY 的统计。收益率、波动率、回撤和年化双边换手率以小数表示。换手使用买卖额之和除以各次重配前开盘组合价值。成交笔数按每次重配中有实质数量变化的 ETF 逐只计数。超额夏普使用每日组合收益减 BIL 收益后计算。末行 `RESULTS_JSON` 对应默认设定。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

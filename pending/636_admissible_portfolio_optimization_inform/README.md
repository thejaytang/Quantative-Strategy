# 636_admissible_portfolio_optimization_inform

## 论文与研究思路

Admissible Portfolio Optimization: Information Constraints, Conditional Efficient Frontiers and the Price of Causal Identification — Alejandro Rodriguez Dominguez（2026）。[arXiv 摘要及版本记录](https://arxiv.org/abs/2610.00147)

论文先按时间可用性及统计分离程度筛选信息，再用选定的信息估计组合矩。第 4.2、4.4–4.8 节与附录 D 给出滚动筛选、估计和评估的分块方法。主样本为 2010–2024 年具有完整数据的 147 只标普 500 成分股，候选库共 180 个序列。主样本使用 378 个交易日筛选、189 或 378 日估计、189 日评估，另有小型个股、行业组合及股债样本。论文声明市场面板及驱动库使用授权数据。本研究按 C221 采用独立的公开 ETF 样本。论文发现预先分散的组合仍存在较强的残差联动，且因子的同期解释能力在滞后后下降。[论文全文 v2](https://arxiv.org/html/2610.00147v2)

1. 每月首个交易日收盘，用估计窗之前的 120 个交易日枚举最多三个驱动的子集，以各行业回归残差的最大绝对配对相关系数排序。优先取统计缺口最小的组合，同分优先取维度更小的组合。0.30 是预设的描述性阈值。超过阈值时仍按最小缺口方案建模，输出会统计超阈值次数。该阈值仅针对线性残差相关，因果识别、严格条件独立、无套利的过滤扩张和决策损失包络均超出此实现范围。
2. 在紧接其后的 120 日估计窗内进行带截距的多资产 OLS。系统风险为因子暴露乘以半衰期 21 日的指数加权因子协方差，再加完整残差协方差。两部分用不同的时间权重，因子模型因此会改变风险估计。因子期望收益取指数加权均值的 15%，残差预测漂移设为零。
3. 在全投资、纯多头、单行业权重上限 30% 下，以 SciPy 求解固定风险厌恶系数 5 的条件均值–方差组合。论文风险分解用于指导估计，行业 ETF、收缩均值、风险权重与成交假设是本研究的预设。论文的市场配置比较主要使用最小方差与对角残差设定。

## 开源同类实现

用论文全名和 `2610.00147` 搭配 `GitHub code replication` 搜索论文实现，并检查作者的公开仓库。另查 `factor model residual covariance Riskfolio-Lib skfolio PyPI`、`QuantConnect mean variance portfolio construction` 和 `Quantopian factor based risk management`。未找到作者针对 C221 发布的完整可运行复现包。以下实现均用作研究参考，代码为独立编写。

- QuantCodeAutomata 的 APO 实验源文件将因子筛选与协方差估计分开，并用贪心搜索在模拟数据上比较最小方差。这里采用小因子库穷举、完整残差协方差及真实 ETF 的逐日开盘撮合。仓库附有限制性许可。[实验仓库](https://github.com/QuantCodeAutomata/qca-e1---controlled-theoretical-validation-of-apo-stag)
- 同一作者的 *Screening-Off Information and Conditional Risk in Portfolio Choice* 配套 MIT 仓库是另一篇论文。其说明展示了冻结因子选择与在后续窗口做协方差比较的设计。这里每月以两个连续的过去区间重估，并使用公开的价格因子。另发现同题压缩包仓库，用于识别复现包入口。[作者配套仓库](https://github.com/AlejandroRodriguezDominguez/screening-off-conditional-risk-portfolio-choice) · [同题压缩包](https://github.com/AlejandroRodriguezDominguez/Screening-Off-Information-and-Conditional-Risk-in-Portfolio-Choice)
- Riskfolio-Lib（BSD-3-Clause）的 `risk_factors` 用 OLS 残差的逐资产方差构成对角矩阵。这里沿用共同风险与残差风险的分解思想，将对角矩阵留给样本内敏感性对照。[源代码文档](https://riskfolio-lib.readthedocs.io/en/latest/_modules/ParamsEstimation.html#risk_factors) · [PyPI](https://pypi.org/project/riskfolio-lib/)
- skfolio（BSD-3-Clause）的教学示例用 ETF 因子与按时间顺序的训练测试切分。这里改用逐月滚动更新、残差相关筛选与次日开盘撮合。[教学示例](https://skfolio.org/auto_examples/mean_risk/plot_13_factor_model.html) · [PyPI](https://pypi.org/project/skfolio/)
- QuantConnect LEAN 提供滚动均值–方差组合构造，Quantopian 教程展示因子风险分解。这里自行实现两阶段历史窗口、成本扣减及连续现金约束。[LEAN 示例](https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/MeanVarianceOptimizationPortfolioConstructionModel.py) · [Quantopian 教程](https://github.com/quantopian/research_public/blob/master/notebooks/lectures/Factor_Based_Risk_Management/notebook.ipynb)

## 数据、切分与撮合

- 数据为 yfinance 免费日线。资产是配置中列出的九只原始 Select Sector SPDR 行业 ETF。五个因子为 SPY、UUP、GLD 的日收益及 IEF 减 SHY、HYG 减 IEF 的日收益差，后二者分别作为期限结构和信用风险的市场代理。利率久期、基金费用和信用暴露会影响这些代理。FRED 普通 CSV 提供当前版本，宏观因子改用同一交易日收盘即可观察的价格代理。BIL 日总收益用于计算超额 Sharpe，基准为同样频率、费用和撮合规则的行业等权组合。[FRED 版本说明](https://fred.stlouisfed.org/docs/api/fred/realtime_period.html)
- 2008-07-01 起获取预热数据。测量期为 2010-01-05 至 2025-12-31。样本内截至 2019-12-31，之后是样本外。同一条逐日模拟跨越切分日，样本外继续使用当时可见的滚动历史。全局模型参数在运行前固定。
- 收盘后生成权重，默认延迟一交易日于开盘成交。开盘先用旧持仓承接隔夜收益，再按开盘价值和扣费后可用金额确定成交量。每笔以成交金额计 5 bps 成本加 5 bps 滑点，买卖两边均扣，现金保持非负。开盘完成撮合后，新持仓承接开盘到收盘收益。可进行分数份额的研究模拟，闲置现金按零利率处理。
- yfinance `auto_adjust=True` 统一调整开收盘，用同标的价格比率计入拆分与派息的总收益影响。头寸按开盘美元价值配比，历史价格的共同缩放因子在比率中抵消。行情缓存保留下载时间。数据缺口触发报错，以免把跨日价格跳变当成单日收益。
- 固定使用九只上市且持续存在的基金。存续筛选与行业分类变更会带来偏差。行业集中度、风格轮动、因子估计误差、极端开盘冲击、复权数据更正和固定交易费率均可影响结论。
- 换手为买卖双方成交额之和除以调仓前开盘价值，按 252 日年化。成交笔数按标的与开盘时点计数。

## 稳健性与前视自检

`PARAM_COMBOS_TRIED: 5`。一次按配置运行正式样本全程，四次仅运行样本内，分别将估计窗改为 90 或 150 日、将成本与滑点同时加倍、仅保留对角残差。每月子集枚举属于固定模型的内部拟合。敏感性检查的结果不参与正式配置选择。

- 信号与成交以交易日索引核对。两段回归窗口截止于信号收盘，成交数量仅依赖开盘时点的信息和先前目标。成交日收盘用于估值。
- 因子全部来自同钟表时点的美股 ETF 收盘行情，跳过经济数据发布时间与历史修订问题。BIL 仅用于事后统计。
- 收益、隔夜涨跌及日内涨跌均用同口径复权价格。未来公司行动造成的历史统一比例调整不进入权重或开盘金额计算。
- 替代配置只传入样本内数据。基准、正式模型和变体均无全样本拟合。样本外表现只用于正式规格的评估。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

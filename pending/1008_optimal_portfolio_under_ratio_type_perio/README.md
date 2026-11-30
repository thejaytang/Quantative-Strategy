# 1008_ optimal_portfolio_under_ratio_type_perio

已回测，待审查，仅用于研究。

## 原论文与策略思路

- 标题　Optimal portfolio under ratio-type periodic evaluation in incomplete markets with stochastic factors
- 作者　Wenyuan Wang, Kaixin Yan, Xiang Yu
- 年份　2024
- 来源与许可　[arXiv:2401.14672](https://arxiv.org/abs/2401.14672) · [arXiv 永久非独占分发许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

论文第 2 节设定一项风险资产、一项恒定利率的无风险资产和一个外生扩散因子。因子影响风险资产的漂移与波动率，也有资产无法对冲的布朗冲击。无限期目标按折现加总相邻评估期的效用，其中评价比率的分母是上一期财富的 `γ` 次幂。第 3 节用鞅对偶和不动点处理幂效用。第 4 节说明，在对数效用和外生因子的条件下，配置决策可归约为单期预期对数增长最大化。定理 4.1 的连续时间最优风险敞口为瞬时条件超额漂移除以条件方差。论文给出理论假设、存在性证明和配置公式，未使用实证数据集或给出历史样本及回测参数。[论文全文](https://arxiv.org/html/2401.14672)

实现保留外生状态和单期条件对数效用。月末以滞后的 `log(^VIX)` 和 `^TNX` 收盘水平为特征。在最近 252 个已完成的样本上逐月重估带截距的岭回归。每个历史特征日对应其后开盘进场、持有 21 个交易日的各 ETF 开盘到开盘对数总收益。特征仅用当期训练窗的均值和标准差标准化，岭惩罚为 1，作用于斜率。将同一历史行的各资产残差一起加回当前条件预测，再取指数形成等权的联合总收益场景。对场景中四只 ETF 的加权终值取对数，最大化其均值。目标权重非负且总和为一，三只股票 ETF 各设 60% 的单项上限，短债 ETF BIL 可取 100%。月内权重随价格漂移。参数按候选建议与离散回测设定预先固定。

## 开源同类实现

以论文全名和 `2401.14672` 检索 `code`、`GitHub`、`replication`，未找到原论文的作者代码或复现包。另检索 `exact Kelly portfolio`、`time series factor model`、PyPI 与 QuantConnect／Quantopian 历史教程。以下材料供方法对照，策略代码独立编写。

- **Riskfolio-Lib（BSD-3-Clause）**。阅读 `Portfolio.optimization` 的 exact Kelly 代码，参考它对给定场景中的组合总收益取对数的做法。本策略先用滞后状态预测 21 日收益，再以联合残差生成条件场景，用 SLSQP 求解。[源码](https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/riskfolio/src/Portfolio.py) · [许可](https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt) · [PyPI](https://pypi.org/project/riskfolio-lib/)
- **skfolio（BSD-3-Clause）**。阅读时间序列因子模型如何由因子收益估计载荷并构造资产收益分布。本策略把前序指数水平当作预测特征，对已到期的月度收益做岭回归，保留同一历史行中的跨资产残差联动。[实现说明](https://github.com/skfolio/skfolio/blob/main/docs/user_guide/prior.rst) · [许可](https://github.com/skfolio/skfolio/blob/main/LICENSE) · [PyPI](https://pypi.org/project/skfolio/)
- **Quantopian Kelly 教程（CC BY 4.0）**。对照教程在均值与方差框架下用 Kelly 规则演示杠杆的做法。本策略在离散联合场景上直接求期望对数效用，并约束多头权重。[教程](https://notebook.community/d00d/quantNotebooks/Notebooks/quantopian_research_public/drafts/kelly/kelly_mv)
- **QuantConnect 滚动优化教程（页面许可未确认）**。对照训练窗口和执行日历的处理。本策略使用固定超参数逐期重估系数。只读参考。[教程](https://www.quantconnect.com/docs/v2/writing-algorithms/optimization/walk-forward-optimization)
- **yfinance（Apache-2.0）**。用其下载 Yahoo Finance 原始日线返回表。[项目及许可](https://github.com/ranaroussi/yfinance)

## 数据、样本与成交

- 只用 Yahoo Finance 免费日线。资产池为 SPY、QQQ、IWM、BIL，外生因子是 Cboe 波动率指数 `^VIX` 和 10 年期美国国债收益率指数 `^TNX`。使用行情中的 `^TNX` 作为利率状态，避免将 FRED 最新历史值按观察日当作当时已发布的数据。原始 yfinance 返回表在转换前按 CSV 保存在 `data_cache/`，首行标出 UTC 抓取时间。[Yahoo Finance](https://finance.yahoo.com/) · [Cboe 国债收益率指数](https://www.cboe.com/us/indices/dashboard/tnx/) · [Cboe 波动率指数方法](https://cdn.cboe.com/resources/indices/Volatility_Index_Methodology_Cboe_Volatility_Index.pdf)
- 下载从 2007-06-01 开始，前段用于预热。样本内是 2009-01-01 至 2017-12-31，样本外是 2018-01-01 至 2025-12-31，边界以实际交易日计。正式回测连续运行，样本外承接组合。SPY 从样本首日开盘买入并持有，初始成交计入相同费用。超额夏普用同期 BIL 总收益作日度对照。
- 执行采用 Yahoo 拆分调整后的开盘和收盘价，`auto_adjust=False`。现金分红和资本利得分配按除息日开盘价再投资，只计入跨过除息日开盘的既有仓位。即将于当日开盘买入的仓位只取得对应的盘中收益。保留既有仓位到成交日开盘，使用开盘价确定数量和成交额，收盘价用于成交后估值。正常月度信号用上月末交易日收盘时的信息，下一个交易日开盘成交。`lag_sessions` 可增加等待期。
- 手续费为单边 2 bps，滑点为单边 3 bps，均按实际买卖金额计。开盘先留足费用，再按可支付规模分配目标权重。允许分数单位，卖出款当期可用，剩余现金不计息且不得为负。不模拟期末平仓。
- `turnover` 为每日买卖双边成交额除以成交前组合价值并按 252 个交易日年化，`n_trades` 为单资产成交笔数。波动率、复合收益率和夏普比率按 252 个交易日年化，最大回撤按每日收盘价值计算。

## 样本内稳健性与前视自查

- `PARAM_COMBOS_TRIED: 5`。一套正式参数，两个回看长度对照（210、294），一套无因子对照（同窗历史终值直接组成场景），一套高成本对照（手续费和滑点各 10 bps）。四个对照均只在截断至样本内的行情上运行。
- **信号滞后。** 训练标签的终点至多到信号日开盘。所有成交在信号日之后，开盘定量在代码中先于当日盘中收益记入组合。
- **可用时间。** 两个指数均额外滞后一个股票交易日，以覆盖指数报价可能晚于 ETF 收盘的情况。对节假日错位只向前取已出现报价，且检查报价时效。公司分配按已经生效的除息日进入收益。
- **拆分与复权。** 组合和标签只用拆分调整价格的相对变化，以及同单位的已生效分配。未来拆分对过去价格与分配的共同缩放在比率中抵消。成交数量不经由当天收盘计算的复权系数。
- **样本隔离。** 固定规格的滚动拟合仅使用当时已到期的标签，OOS 不参与变体评估或参数选择。OOS 按固定规则使用当时已经观察到的新行情继续滚动。

在行情快照上自查了月末信号与成交间隔、训练标签的截止时间、截断样本前后的权重和成交一致性、晚到报价和成交日收盘价扰动、拆分比例变化、开盘费用及现金守恒。

在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。

## 已知缺陷与局限

- 无独立非作者审查
- 固定 ETF 池事后选定，偏向现存且流动性较好的产品，存在生存者和品种选择偏差。股票 ETF 有重叠敞口，单项上限无法消除共同市场风险。
- IS/OOS 是回溯式日期切分。大部分样本外年份早于论文发表，结果仍属于历史模拟。
- 21 日标签重叠，有效独立样本数较少。回归只改变对数收益的条件位置，假设同一历史窗的残差分布适用于当前状态，可能低估危机状态下的共同尾部风险。21 日评估期限与各自然月长度不完全相同。
- 成交模拟使用日线开盘价、分数单位及即时卖出款，并在除息日开盘合成再投资。未模拟实际到账日、买卖价差的变化、排队、部分成交、税费、容量和随规模变化的冲击。BIL 含基金费率和市场价格波动，只近似无风险资产。费用在模拟成交中扣除，优化目标采用费前场景收益。
- Yahoo 历史报价和分配来自单次快照，缺少历史交付时间戳，可能被更正或回填。因子滞后覆盖正常报价时间，无法恢复供应商每个历史时点的版本。各资产共缺的交易日无法由同一数据源识别。
- 未复现论文的连续扩散、连续仓位、幂效用、无限期折现、不动点值函数及鞅对偶求解，也未对理论市场的参数进行校准。[原论文](https://arxiv.org/abs/2401.14672)

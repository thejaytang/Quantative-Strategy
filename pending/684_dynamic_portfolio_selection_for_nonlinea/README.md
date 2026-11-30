# 684_dynamic_portfolio_selection_for_nonlinea

研究用跨资产 ETF 动态配置，待审。

## 论文与策略

Dynamic portfolio selection for nonlinear law-dependent preferences，Zongxia Liang, Jianming Xia, Fengyi Yuan，2023。[arXiv 原始预印本](https://arxiv.org/abs/2311.06745)

论文研究连续时间布朗运动市场中依赖终值财富条件分布的时间不一致问题。第 3 节用分布泛函导数和随机最大值原理建立均衡条件。第 4 节给出确定性系数下的 CRRA 比例策略，第 5 节给出 CARA 金额策略。第 6 节的随机系数加权效用对应耦合二次倒向随机微分方程，适定性证明依赖该示例的特殊结构。原文及线上附录给出理论条件和例子，没有实证资产池、数据样本、样本期或回测参数。[预印本全文](https://arxiv.org/html/2311.06745) · [期刊线上附录](https://pubsonline.informs.org/doi/suppl/10.1287/moor.2023.0345/suppl_file/moor.2023.0345.sm1.pdf)

本次采用第 5 节式 (5.1)、式 (5.2) 及注记 5.2 的混合 CARA 金额均衡。每月用截至信号日收盘的 252 个交易日总收益，估计四只风险 ETF 相对 BIL 的年化漂移 `μ` 和协方差 `Σ`。漂移向零收缩 50%，协方差向自身对角阵收缩 20%，并加微量对角正则项。在同一窗口中，另将四只风险 ETF 的等权日收益复利成路径，计算窗口内逐日峰值回撤。令 `D` 为最深 20% 日回撤的平均深度，`p = 0.10 + 0.80 D / (D + 0.08)` 为高风险厌恶成分的权重。两个绝对风险厌恶系数固定为 3 和 15，对应混合函数 `F(x) = (1-p)(1-exp(-3x)) + p(1-exp(-15x))`。

每次把滚动估计的系数与 `p` 冻结在未来 63 个交易日的假设规划期内。对正态零均值方差 `y`，通过 `E[F(√y Z - H(y))] = 0` 求确定性等价偏移 `H(y)`，再求导数比 `G(y) = E[F′] / E[-F″]`。以 `q = μᵀΣ⁻¹μ` 为平方夏普强度，从 `y(0)=0` 积分 `dy/ds = q G(y)²` 至规划期，得到当期无约束金额信号 `G(y)Σ⁻¹μ`。每次以当期资本单位归一化，再按 `Σ` 距离投影到长仓约束下，每只风险 ETF 上限 50%、风险资产合计上限 100%，剩余配给 BIL。下月重新估计。回撤状态、滚动估计、资本归一化、仓位约束及成交摩擦是本研究的离散化设计。连续时间定理对应冻结系数下的无约束模型，本回测的投影及滚动规则没有跨期均衡保证，也没有求解第 6 节的方程。

## 开源同类实现

原文官方策略代码或直接复制包为 `none found`。检索了 arXiv、作者论文页、期刊附录、GitHub、Zenodo、Papers with Code、PyPI、QuantConnect 和 Quantopian，检索词包括 `"2311.06745" github replication code`、`"10.1287/moor.2023.0345" online companion Liang portfolio`、`"nonlinear law-dependent preferences" portfolio Quantopian QuantConnect PyPI github` 及 `portfolio drawdown risk rolling optimization Riskfolio-Lib skfolio`。作者及期刊提供的是理论附录和讲义。[作者论文目录](https://fy-yuan.github.io/publications/) · [作者讲义](https://fy-yuan.github.io/assets/Nonlinear_slides.pdf) · [期刊补充材料](https://pubsonline.informs.org/doi/suppl/10.1287/moor.2023.0345)

- Riskfolio-Lib（BSD-3-Clause）。阅读 `CDaR_Abs` 的回撤尾部聚合方法。该函数对未复利路径计算条件回撤，Riskfolio 的组合优化可以直接惩罚回撤。本策略在复利等权参考路径上聚合尾部回撤，用它改变 CARA 混合权重，再由论文的有限期限均衡式算风险容忍度。参考思路，独立实现。[回撤源码](https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/RiskFunctions.py) · [许可证](https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt) · [PyPI](https://pypi.org/project/riskfolio-lib/)
- skfolio（BSD-3-Clause）。阅读均值—方差—回撤约束教程及滚动优化教程中的训练、未来评估窗口和参数搜索流程。本策略固定默认参数，滚动估计漂移与协方差，显式模拟下一开盘的成交和成本。参考时序和约束设计，独立实现。[回撤约束教程](https://skfolio.org/auto_examples/mean_risk/plot_4_mean_variance_cdar.html) · [滚动优化教程](https://skfolio.org/auto_examples/online_learning/plot_3_online_portfolio_optimization_evaluation.html) · [源码和许可证](https://github.com/skfolio/skfolio) · [PyPI](https://pypi.org/project/skfolio/)
- QuantConnect 的 Alpha Streams 组合 Notebook 为月度历史窗口优化示例，优化目标为 Sortino，输入为各信号流收益。本策略参考其月度更新思路，使用 ETF 行情自行计算资金预算和时序。[Notebook 发布页](https://www.quantconnect.com/forum/discussion/11373/alpha-streams-portfolio-optimization-notebook/)

## 数据与成交

- 行情来自 yfinance 的 Yahoo Finance 免费日线。股票 SPY、中期美债 IEF、长期美债 TLT、黄金 GLD 和短期国库券 BIL 均为美国上市 ETF。BIL 日总收益也是超额夏普的代理。`data_cache/` 保存行情和实际下载时间。[yfinance 下载文档](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 预热请求始于 2007-07-01。正式回测使用 2009-01-02 至 2025-12-31 的交易日，IS 截至 2018-12-31，OOS 从 2019-01-02 起。IS 期末头寸和现金延续至 OOS。基准为同一资产池的月度等权配置，使用同一成交时点和费率。
- 样本首日及此后每月第一个交易日开盘调仓，信号截止到此前的第 `signal_lag_sessions` 个交易日收盘，默认为上一交易日。按照开盘估值和当时的资金预算计算成交额，先计卖出净额，再扣买入总额，成交后按当日收盘估值。买卖分别按成交额计 5 bps 成本和 5 bps 滑点。允许碎股，现金不计息且不得透支。
- `auto_adjust=False` 使用 Yahoo 已做拆股调整的开盘和收盘价。现金分派与资本利得分配按除息日开盘在原 ETF 中再投资，只有此前持有的份额享有当日分派。隔夜收益为 `(开盘价 + 分派) / 前收盘价`，日内收益为 `收盘价 / 开盘价`，相乘为该日总收益倍数。成交量以美元成交额模拟。换手为买卖额之和除以成交前的开盘组合价值，按 252 个交易日年化。成交次数按 ETF 的实质买入或卖出逐笔统计。

## 前视自查

- **信号滞后**。月初识别只比较当前及上一交易日所属月份。调仓的滚动估计切片截止到信号日，成交日收盘价只参与成交后的估值和后续信号。开盘预算和成交额只依赖旧头寸、现金、当日开盘和当日生效分派。
- **数据发布时点**。信号只用已结束交易日的 ETF 行情和届时已生效的分派。执行仅在分派除息生效当日及以后反映该分派，分派再投资采用指数模拟约定。没有需另设发布延迟的财报、宏观或修订数据输入。BIL 按相同滞后参加估计。当日 BIL 收益用于事后计算超额夏普。
- **拆股与复权**。拆股调整对历史开盘价、收盘价和相同份额口径的分派施加同一尺度；模型只使用比率，未来拆股引入的共同尺度因子在此前比率中抵消。未启用 yfinance 行情修补，显式分派与总收益调整各使用一次。
- **IS / OOS**。默认及稳健性参数在回测前固定。每个稳健性案例只运行到 IS 结束；OOS 仅运行默认策略，继续采用逐月滚动估计。各分段从本段期初价值单独计算累计收益和回撤。

## 稳健性与风险

`PARAM_COMBOS_TRIED: 7` 包括默认和六组样本内对照。分别设定回看期为 210、294 个交易日或规划期为 42、84 个交易日；另测试固定高厌恶混合权重 `p=0.5`，以及成本与滑点同时翻倍。正式输出使用默认配置。

固定使用目前仍存续且有长历史的 ETF，存在资产池选择和幸存者偏差。样本外包含论文发布前的日期，属于事后历史检验。短窗口漂移和协方差有估计噪声，冻结系数和正态模型可能遗漏厚尾或快速相关性变化。回撤压力状态有滞后，股债也可能同跌。分派按除息日再投资、碎股、同步开盘和固定滑点都是模拟简化，实体分派付款时间及市场冲击未建模。

在本目录运行。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

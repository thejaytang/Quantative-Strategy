# 1007 两阶段均值–CVaR 跨资产配置

研究状态为已回测，待独立审查。

## 论文与策略思路

**Time-Consistent Asset Allocation for Risk Measures in a Lévy Market**，Felix Fießinger, Mitja Stadje，2023。首版采用 arXiv 非独占分发许可，修订版 v7 采用 CC BY 4.0。 [候选来源](https://arxiv.org/abs/2305.09471) [2023 年首版](https://arxiv.org/abs/2305.09471v1) [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

论文以终值相对于无风险滚存基准的损益为目标，在每一时点最大化期望效用减去风险惩罚。第 3 节给出含平均在险价值（AVaR，即 CVaR）的风险度量类。第 4 节定义子博弈均衡，用逆向归纳先确定后续决策，再求当前时点对后续决策的最优回应。第 5 节在额外条件下把离散解联系到扩展 HJB 方程。首版第 7 节采用参数化 Black–Scholes 模型，修订版加入 α 稳定跳跃过程的模拟。数值例以 VaR 对比均值–方差，包括不同期限与预承诺解的对比。论文没有 ETF 历史样本、成交规则或样本外回测。 [2023 年首版](https://arxiv.org/abs/2305.09471v1) [修订版](https://arxiv.org/abs/2305.09471)

本实现保留相对无风险收益、尾部风险惩罚和逆向归纳。每两个月在首个交易日收盘后，从过去 252 个交易日按 5 日间隔抽取 21 日同步区块，构造各 ETF 相对 DTB3 滚存收益的情景。随后求出两个连续月度调仓的目标，周期内固定情景分布。

1. 第二阶段先最大化情景平均超额收益减去 95% CVaR 的惩罚，风险厌恶系数固定为 0.25。
2. 第一阶段从同一联合资产分布独立抽取两个区块，把第一阶段超额收益以信号时可用的短票利率滚存后，与固定的第二阶段超额收益相加。针对该终值损益求第一阶段的均值–CVaR 最优权重。两个阶段都用 SciPy HiGHS 解线性规划，五只 ETF 权重非负且和为一。
3. 次月以同一情景分布所求得的第二阶段目标调仓。随后开启新周期，更新历史窗口。样本外仍按这一规则更新情景。

论文数值例提供了 0.25 的风险厌恶参数参考。ETF 集合、区块跨度、置信水平、循环结构和费用是本研究的固定设定。上述离散模型采用线性效用和线性风险惩罚，两阶段收益按加法近似，CVaR 对负超额收益求值。 [论文](https://arxiv.org/abs/2305.09471)

## 开源同类实现

使用 `"Time-Consistent Asset Allocation for Risk Measures in a Lévy Market" Fießinger Stadje code GitHub replication`、`"2305.09471" code github replication jupyter`、`QuantConnect Quantopian rolling CVaR portfolio optimization notebook` 和 `PyPortfolioOpt Riskfolio-Lib CVaR PyPI` 检索作者材料、GitHub、教程、研究笔记本和 PyPI。未找到 C426 的作者代码或复现包。下列两个实现用于核对数学建模，代码独立编写。

- **PyPortfolioOpt EfficientCVaR，MIT。** 参考分位阈值与逐情景超额损失的线性约束。原实现用 CVXPY 生成单期均值–CVaR 有效前沿。本实现用 SciPy 稀疏线性规划，并在第一阶段的约束中加入固定续期收益。 [源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py) [许可](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE) [PyPI](https://pypi.org/project/pyportfolioopt/)
- **Riskfolio-Lib Portfolio，BSD-3-Clause。** 参考单期的均值减风险惩罚目标与 CVaR 损失符号。本实现的两阶段顺序、区块情景、发布时间和成交模型来自本研究设定。两个开源库都没有用于求解本论文的子博弈。 [源码](https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py) [许可](https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt) [PyPI](https://pypi.org/project/riskfolio-lib/)

## 数据、样本与执行

- **数据。** 通过 yfinance（客户端采用 Apache-2.0）读取 Yahoo Finance 的 SPY、QQQ、IWM、TLT、IEF 与 BIL 日线和除息事件。FRED 的 DTB3 是三个月国库券贴现率，标注为公有领域并请求署名。按假定 91 天、贴现报价基准 360 天换算成日历日滚存因子，用于优化中的无风险参照。 [Yahoo Finance](https://finance.yahoo.com/) [yfinance 许可](https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt) [DTB3 数据说明](https://fred.stlouisfed.org/series/DTB3) [FRED CSV](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3)
- **日期。** ETF 拉取起点为 2007-06-01，用于热身。样本内设为 2009-01-01 至 2017-12-31，样本外设为 2018-01-01 至 2025-12-31，以该区间内的交易日为准。分界处延续头寸与待收分配。
- **信号和成交。** 每个调仓月的首个交易日收盘后确定本月权重，默认延迟一个交易日，在下一交易日开盘成交。按上一收盘结转头寸，用当日开盘重估可用资金并计算成交量。买卖滑点各 5 bps，手续费按滑点后成交金额各扣 5 bps。允许零碎份额，模拟卖出所得在同次调仓可用，买入规模受扣费后的可用资金约束。可用现金利率设为零。
- **拆分与分配。** `auto_adjust=False`。采用 Yahoo 已按拆分统一口径的 `Open` 和 `Close`。信号与 BIL 日收益按前一收盘、当日收盘及除息日现金分配计算总回报。模拟仅给除息前一收盘已持有的份额记入应收分配，满 35 个日历日后的首个交易日开盘释放为现金，含到期当日。应收分配计入收盘估值。
- **基准与统计。** SPY 单资产基准用同一开盘和费用规则建仓，每月在相同调仓日投入可用分配现金。样本内、样本外和全期的基准指标均打印，JSON 中的 `benchmark` 为全期基准。按 252 个交易日年化，超额夏普减去 BIL 的同期日总回报。每次以买卖金额绝对值之和除以当次开盘可用组合价值，期内加总并年化为换手率。成交笔数按有实质成交的标的计。
- **数据缓存。** 本地 `data_cache/` 保存带 `# fetched_at=` 首行的原始快照。FRED 保留 CSV 响应字节。Yahoo 接口返回表格，快照直接将该表格序列化为 CSV，包括未参与计算的列。脚本打印各来源抓取时间。

在本目录用现有环境运行。

```sh
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视自查

- `PARAM_COMBOS_TRIED: 5`。一组默认参数。四组预先指定的替代设定仅在样本内运行，分别将风险厌恶系数改为 0.20 或 0.30、用单阶段 CVaR 权重替代第一阶段的逆推权重，以及将手续费与滑点各提高至 10 bps。单阶段对照保持相同的情景更新周期和调仓日。正式输出使用默认设定。
- **信号滞后。** 情景窗口的最晚终点为信号日收盘。第二阶段目标更早确定。成交量由滞后交易日的开盘及此前可用资金决定，成交日收盘用于随后估值。
- **发布时间。** DTB3 从观测日起推迟三个美国联邦工作日后才可使用。缺值只以前向方式沿用已可用的观测，历史利息区间使用区间起点收盘时已可用的利率。
- **拆分与分配。** 拆分调整后的开盘和收盘用于同一份额口径，模型仅使用价格比例和除息事件。未来分配不用于此前收益或调仓，除息日应收分配不用于当日购买。
- **样本隔离。** 各替代设定只接收截至样本内末日的数据。脚本重新计算截断版与全期默认策略，逐次比较样本内成交日期和权重。样本外按固定规则滚动应用历史窗口。

## 已知缺陷与局限

- 无独立非作者审查
- 事后固定五只存续且流动性较高的 ETF。未重建当期基金集合、退市产品或可替代标的，存在幸存者偏差与选择偏差。SPY、QQQ、IWM 有共同美国股票风险，TLT 与 IEF 有共同久期风险。
- 样本外是回溯划分。标的、模型形式和分界点在历史发生后确定，不能替代前瞻观察，也没有覆盖同一研究项目的候选筛选偏差。
- 论文允许一般风险度量和非线性效用，连续时间模型采用参数化 α 稳定过程并在额外假设下求扩展 HJB 均衡。本实现只近似两阶段加法损益，假设阶段间独立且两个月内情景分布固定，并在实际模拟中按当期开盘资金调整规模。离散模型中的均衡结果限于该情景和约束，不能推广到真实市场或原论文数值案例。
- 移动区块相互重叠且样本较短，极端事件的有效独立样本量有限。固定 21 日的区块与实际开盘之间的持有期也有偏差。尾部和均值估计易随市场状态改变。全投资约束允许个别 ETF 权重集中，模型也没有预计两次成交的成本。CVaR 惩罚不构成最大亏损约束。
- 成交假设包括开盘一次性成交、固定比例摩擦、零碎份额、卖出立即可用和零现金利息。模拟未计市场冲击、税费、交易中断或结算摩擦。统一的分配收款延迟近似实际支付日，信号按除息日总回报计算，执行中现金到账前无法再投资。
- FRED 和 Yahoo 使用抓取时的历史版本，无法重建逐日初次发布版本。国库券发布时间采用保守近似，临时发布异常和修订历史不可见。Yahoo 历史价格与分配记录可能更正，固定来源的缺口也未用其他数据填补。BIL 含费用、跟踪误差及收盘定价波动，只是超额夏普的短票参照。

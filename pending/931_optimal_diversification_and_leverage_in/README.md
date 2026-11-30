# 931_optimal_diversification_and_leverage_in

研究用途，待审查。

## 论文与策略

**Optimal Diversification and Leverage in a Utility-Based Portfolio Allocation Approach**，Vladimir Markov，2025。arXiv 非独占分发许可。 [论文来源](https://arxiv.org/abs/2503.07498) · [第 4 版全文](https://arxiv.org/html/2503.07498v4) · [许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

论文用指数效用决定横截面的分散配置，再用对数效用的期望和方差决定总体风险敞口。正文用确定性等价的赌局和典型标普 500 参数解释选择，附录讨论厚尾、协方差不确定性和压力情景。论文没有历史资产池、回测样本、交易成本或可直接复跑的回测代码。

- 第一层采用论文式 (9) 的高斯情形。用过去 252 个交易日的日总回报估计均值和样本协方差，并按 21 个交易日预测期缩放。将均值估计误差近似为对角矩阵，日方差除以样本数后乘以预测期平方，加到预测协方差中。用 SLSQP 最大化指数效用的确定性等价，风险厌恶参数取论文示例中的 3.4。对风险资产组合施加纯多头、权重和为 1、单只 ETF 权重不超过 45% 的约束。
- 第二层采用式 (39) 和 (43) 的做法，以风险组合的预测超额收益除以其预测方差和 `1 + λ`，其中预测方差已计入均值不确定性。默认 `λ = 1`，得到半凯利敞口。将敞口限制在 0% 至 100%，其余为现金。公式直接使用超额收益，避免重复扣除无风险利率。
- 工程实现使用滚动样本均值、有限样本均值误差和固定约束。论文还推导了非平稳随机漂移、Wishart/Gamma 协方差不确定性、非对称拉普拉斯分布、二元下注、其他效用函数和压力情景。这些扩展均未进入默认模型。

## 开源同类实现

检索了论文标题、作者及编号 `2503.07498`，并在 GitHub、PyPI 和 QuantConnect／Quantopian 研究材料中用 `portfolio exponential utility`、`Kelly criterion portfolio optimization` 和 `Half Kelly portfolio allocation` 检索。未找到该文的作者代码或直接复现包。以下两项仅作为方法参考，未引入其代码、数据或依赖。

- **Riskfolio-Lib 教程 21**（BSD-3-Clause）。源笔记本比较历史样本上的算术、近似对数和精确对数目标，使用 MOSEK 求解。它帮助区分直接优化多资产对数回报与在风险组合确定后计算敞口的两种做法。本实现采用后者，逐月滚动，使用 SciPy，并显式模拟次日开盘和费用。 [源笔记本](https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/Tutorial%2021%20-%20Logarithmic%20Mean%20Risk%20Optimization%20%28Kelly%20Criterion%29.ipynb) · [许可](https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt) · [PyPI](https://pypi.org/project/riskfolio-lib/)
- **skfolio `MeanRisk`**（BSD-3-Clause）。源码中的 `MAXIMIZE_UTILITY` 将预测收益与风险惩罚组合。它提供了核对高斯指数效用目标及预算约束的参照。本实现采用论文的均值不确定性修正，并独立计算半凯利敞口和有现金约束的开盘成交。 [源码](https://github.com/skfolio/skfolio/blob/main/src/skfolio/optimization/convex/_mean_risk.py) · [许可](https://github.com/skfolio/skfolio/blob/main/LICENSE) · [PyPI](https://pypi.org/project/skfolio/)

## 数据与执行

- Yahoo Finance 经 yfinance 获取 `SPY`（美国股市）、`EFA`（美国以外发达股市）、`IEF`（中期美债）、`TLT`（长期美债）、`GLD`（黄金）及 `BIL`（超额夏普参考）的日频行情。使用 Yahoo 拆股归一后的 `Open` 和 `Close`（`auto_adjust=False`），加除息日分红及资本利得分配构造总回报。策略和基准在开盘前将当天分配计入前一日持有者的现金；当天开盘买入者不享有该分配。 [Yahoo Finance 行情](https://finance.yahoo.com/quote/SPY/history/)
- FRED 的 DGS3MO 三个月期美国国债收益率用于预测超额收益和计提现金收益。观察日期加 7 个日历日后才可用，缺值只向前沿用。现金按上个收盘可见的利率及实际日历天数以 ACT/365 近似计息。FRED CSV 保留响应字节，Yahoo 缓存保留 yfinance 返回的未经策略处理的表，按 CSV 序列化。缓存首行记录实际抓取时间。 [FRED 序列](https://fred.stlouisfed.org/series/DGS3MO) · [FRED CSV](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS3MO)
- 下载起点为 2007-06-01，绩效区间覆盖 2009 至 2025 年。IS 为 2009 至 2018 年，OOS 为 2019 至 2025 年，跨界延续组合和历史滚动窗口。SPY 基准在第一个回测交易日开盘买入并持有，承担同样的开仓费用和滑点，现金分配按同一规则处理。
- 每月首个交易日开盘调仓，默认只使用上一交易日收盘及更早的数据生成目标权重。开盘用前收仓位在当日开盘的市值和当时现金计算成交量。先卖后买，每边按成交名义额计 3 bp 费用和 5 bp 滑点；资金不足时按比例缩减买入，现金保持非负。成交后才使用当天收盘价做绩效记账。换手率为累计双边成交额相对各次开盘组合价值的比例，成交数按每个有成交的 ETF 计。

## 稳健性与前视自检

- 固定默认规格。稳健性比较仅使用 IS，逐项改变回看窗口（210、294）、指数效用风险厌恶（2.7、4.1）和对数效用方差惩罚（0.75、1.25），并加做佣金和滑点各翻倍的压力情景。默认规格与七个变体共八组，基准独立计量。输出中的 `ROBUSTNESS` 段报告实际运行结果，`PARAM_COMBOS_TRIED: 8` 记录试验总数。
- 信号切片在成交前至少一个交易日终止。开盘成交使用开盘价和前一收盘价维护的仓位，成交日收盘价仅用于收盘估值和后续信号。FRED 先做七日发布延迟，现金收益再用上个交易日已可见的利率。
- 拆股归一的价格只用于比值计算，后续拆股对同一 ETF 的共同缩放会在比值中抵消。分配在除息日计入，回看窗口不读取未来分配。敏感性运行使用截到 IS 的输入，默认规格在 OOS 前冻结，OOS 的历史窗口可包含当时已发生的 IS 观察。

在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。脚本打印各时段绩效、基准、抓取时间和参数试验次数，末行为 `RESULTS_JSON`。

## 已知缺陷与局限

- 无独立非作者审查
- ETF 池为事后选定且固定，采用目前存续的基金，存在幸存者偏差及资产选择偏差。样本和 IS／OOS 分界也是事后研究设定，OOS 属于历史留出样本。
- 采用历史均值预测超额收益，估计噪声和制度切换可造成权重偏移。对角均值误差忽略了均值估计的资产间相关性；固定协方差估计和高斯近似忽略尾部、偏度及分布变化。未复现论文的完整非平稳复合分布、其他风险模型和效用目标。 [论文](https://arxiv.org/abs/2503.07498)
- 归一化风险组合舍弃了论文中指数效用解自带的敞口尺度。无借款约束使半凯利敞口常落在全现金或满仓的边界，测试中的 IS 方差惩罚变化没有改变回测路径。
- ETF 开盘模拟为可分割单位，未建模盘口、竞价冲击、成交量容量、停牌中无法成交或逐笔结算。分配在除息日即视为现金，实际支付可能延后。国债收益率是现金计息代理，忽略实际现金产品收益差、利率期限结构、税费与结算细节。
- Yahoo 行情和分配数据、FRED 利率均可能被追溯修订。缓存为单次抓取快照，没有历史版本或逐笔发布时间。七日滞后保守近似常规发布时间，不能还原事后修订或长时间发布中断。跨市场假日、汇率、市场压力下的相关性变化和 ETF 跟踪误差仍会影响结果。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

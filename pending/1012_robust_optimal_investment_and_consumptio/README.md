# 1012_robust_optimal_investment_and_consumptio

待审查 · 已回测

## 研究思路与论文来源

**Robust optimal investment and consumption strategies with portfolio constraints and stochastic environment**，Len Patrick Dominic M. Garces, Yang Shen，2024 年预印本。原文采用 arXiv 非独占传播许可 1.0。2025 年刊于 *European Journal of Operational Research*。 [预印本](https://arxiv.org/abs/2407.02831) · [许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/license.html) · [期刊](https://doi.org/10.1016/j.ejor.2024.12.010)

论文在随机系数的连续时间扩散市场中，求带凸约束的投资和消费策略。投资者具有幂效用，利用相对熵惩罚限制对手对布朗运动漂移的扭曲。第 3 节用随机 HJBI 方程和 BSDE 求策略，并用 BMO 鞅理论证明最优性。第 4 节在系数为确定性函数时令 BSDE 的扩散项为零，将消费问题化为 ODE，将投资问题化为对可行风险敞口的加权投影。第 4.2 节使用三年期限、两项假设风险资产、三个独立布朗冲击和表 1 给定的参数，比较限制卖空和消费上下界对效用损失的影响。数值实验采用假设模型和参数，没有历史行情或回测样本。

本策略在每个调仓点冻结过去 252 个交易日的参数。风险资产为 SPY（美股）、TLT（美国长期国债）和 GLD（黄金）。用各资产相对于 BIL（美国短期国库券 ETF）的日总收益差估计年化均值向量 `m` 和协方差 `Σ`。协方差向自身对角线收缩 10%，再令 `Σ = L Lᵀ`，其中 `L` 是按配置资产顺序计算的 Cholesky 因子。用 `w` 表示三个风险资产的权重，最大化

`mᵀw − κ√(wᵀSw) − wᵀ(γΣ + L diag(η)Lᵀ)w/2`

令 `S = (252/n)Σ` 近似年化样本均值的估计协方差，`n` 为窗口观测数。椭球半径 `κ = 0.5` 决定最坏情形均值折减，求解时为范数加极小平滑项。论文式 (4.6) 的确定性投资解对应一个二次目标，其曲率含风险厌恶 `γ` 与冲击模糊厌恶 `η`。这里取表 1 的 `γ = 4` 和 `η = (1, 3, 5)`，把后者施加到基于 ETF 顺序分解的冲击上。两个惩罚分别表达样本均值估计误差和对冲击漂移的模型不确定性。每项风险资产权重介于 0 和 70%，合计至多 100%，剩余权重配置到 BIL。椭球、协方差收缩、滚动窗口、资产约束和 BIL 均为离散回测的设定。

## 开源同类实现

- 原论文作者代码或专用复现包为 none found。检索了论文和 arXiv、GitHub、PyPI、教程及 QuantConnect/Quantopian 类笔记本。检索词包括 `"2407.02831" (code OR replication OR notebook) GitHub PyPI QuantConnect Quantopian`、`"Garces" "Shen" "Robust optimal investment and consumption" replication code data github zenodo supplementary`、`robust mean variance uncertainty portfolio ellipsoid notebook optimization`。
- skfolio（BSD-3-Clause）。阅读了 `EmpiricalMuUncertaintySet.fit` 和不确定集示例。参考样本均值协方差与观测数的关系，以及对最不利均值的范数折减。该示例求解均值–CVaR 并演示交叉验证。本策略保留协方差的非对角项，固定椭球半径，使用论文的冲击惩罚和滚动开盘成交。 [项目](https://github.com/skfolio/skfolio) · [PyPI](https://pypi.org/project/skfolio/) · [估计器源码](https://skfolio.org/_modules/skfolio/uncertainty_set/_empirical.html) · [教程](https://skfolio.org/auto_examples/mean_risk/plot_9_uncertainty_set.html)
- PyRPO（MIT）。阅读了 `_robust_return`、`optimize` 和回测实现。其椭球以单资产标准误缩放暴露，可按日收益模拟固定权重或滚动权重。本策略使用全协方差椭球和单独的冲击惩罚，显式在开盘模拟成交，并按两侧成交额扣除费用和滑点。 [项目及许可](https://github.com/datstat-consulting/PyRPO) · [源码](https://github.com/datstat-consulting/PyRPO/blob/main/PyRPO.py)
- MOSEK《Portfolio Optimization Cookbook》及配套示例（代码复用许可未确认）。第 10 章以椭球内层最小化导出均值惩罚，提供了与本策略对照的单期锥优化形式。本策略用 SciPy 求解，单独引入论文的冲击惩罚。以上参考均用于理解方法，程序为独立实现。 [第 10 章](https://docs.mosek.com/portfolio-cookbook/robustopt.html) · [配套示例](https://github.com/MOSEK/PortfolioOptimization)

## 数据、样本与执行

- 四只 ETF 的免费日线由 yfinance（Apache-2.0）从 Yahoo Finance 下载。缓存保留 yfinance 返回的完整原始表的 CSV 字节及首行 UTC 抓取时间。Yahoo Chart 的网络原始响应为 JSON。 [yfinance 许可](https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt)
- 行情从 2007-06-01 开始供预热。正式样本为 2010-01-04 至 2025-12-31。样本内截至 2019-12-31，样本外为 2020-01-02 至 2025-12-31，延续切分前的仓位和现金。
- 每月首个交易日按前一个交易日收盘后的目标在当日开盘成交，默认滞后一个交易日。数量以开盘价和开盘可用资产计算。每条买卖腿分别扣 3 bp 费用和 2 bp 滑点。求解费用后的成交规模，确保现金非负。现金余额按零利率处理，份额可为小数。
- 开盘和收盘价使用 Yahoo 的拆股复权口径。信号总收益以当日收盘价加当日除息分配除以前收盘价计算。回测对前收盘已持有的份额在除息日收盘计入应收分配，经过 30 个自然日后在下一可用开盘到账。应收分配不参与成交规模计算。
- 基准按同一调仓日历、成交规则和成本对 SPY、TLT、GLD 等权调仓。普通夏普使用零利率。超额夏普使用 BIL 的当日收盘至收盘总收益。收益、波动和夏普按每年 252 个交易日年化。换手为每次各腿绝对成交额之和相对开盘成交前可用资产的累计比例，笔数按成交腿计。
- 在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。脚本打印样本内、样本外、全期及同期基准，末行为 `RESULTS_JSON`。

## 稳健性

实际运行的策略组合数为六组，输出为 `PARAM_COMBOS_TRIED: 6`。其中默认设定一组，另五组仅在样本内运行。椭球半径分别改为 0.25 和 0.75，冲击模糊厌恶系数分别整体乘以 0.5 和 1.5，再独立检查费用和滑点各提高至原来的三倍。每个情景只改变一类设定。等权基准作为固定对照。默认设定用于正式结果。

## 前视自查

- 信号与成交。窗口末端是调仓前的信号日收盘。开盘成交时仅使用已确定的目标、当日开盘和可用资金。成交日收盘只用于成交后的估值和之后的信号。
- 数据可得时间。输入均为 ETF 日线和除息分配。收盘价和当日除息分配最早用于当天收盘后的信号。BIL 的当日实现收益在收盘后进入超额收益统计。本策略没有经济数据发布序列。
- 拆股和分配。使用同一拆股口径的开盘和收盘价，用本期除息分配计算收益。计算目标时没有使用后来分红倒推的全历史复权因子。回测用前一交易日持有的份额确认分配，到账前无法动用。
- 样本分离。默认和五个稳健性情景均预先固定，情景模拟在样本内结束。样本外每次重新估计所用窗口均截至当时信号日，跨越切分点的历史仍可作为已知观测。
- 自查复跑中，改动样本外 SPY 报价与分配后，样本内目标和每日结果完全一致。改变成交日收盘价后，同日成交笔数和换手保持一致，收盘估值随价格变化。模拟后续拆股对历史价格及分配的共同缩放，先前目标与结果完全一致。另核对了缓存中 BIL 在 2017-11-30 的拆股，拆股前后报价采用同一份额口径。

## 已知缺陷与局限

- 无独立非作者审查
- 四只 ETF 是事后选定且持续存在的固定资产池，带有选择和生存偏差。2020 年切分是回顾性设定，样本外仍属于历史回放。单一时间切分和有限的样本内敏感性覆盖不了所有市场环境。
- 把论文的连续时间控制简化成冻结参数的月度配置。省略随机系数模型、跨期对冲、消费上下界、终值效用和反事实效用损失。ETF 冲击采用顺序敏感的 Cholesky 分解，三个模糊厌恶系数的经济含义依赖资产排序。 [原论文](https://arxiv.org/abs/2407.02831)
- 滚动样本均值、协方差和独立观测近似对结构变化、自相关及尾部风险敏感。椭球和熵式惩罚都压低风险敞口，无法从实盘观测独立识别二者的作用。小资产池仍有股债同跌、长久期和黄金回撤风险。BIL 有价格风险、费率及分配差异，以其作为短期无风险利率的近似。
- 采用开盘价格加固定滑点、允许小数份额并用同批卖出回款支持买入。实际开盘流动性、成交延迟、市场冲击、结算、税费和分配支付日可能不同。未投入现金零收益，分配支付期限用统一假设代替。
- Yahoo Finance 快照没有逐日发布版本。历史报价、拆股和除息记录可能有缺漏、纠错或事后修订。新抓取的快照可能产生不同结果。

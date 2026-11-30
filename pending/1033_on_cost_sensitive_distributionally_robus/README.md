# 1033_ on_cost_sensitive_distributionally_robus

研究策略，待审查。以月度为单位，在美国行业 ETF 和短期国债 ETF 之间配置。用滚动历史情景估计复合回报，在对数增长目标内同时计入相关性驱动的回报不确定性和换手摩擦。

## 论文与改写

On Cost-Sensitive Distributionally Robust Log-Optimal Portfolio，Chung-Han Hsieh, Xiao-Rou Yu，2024。预印本采用 arXiv 非独占分发许可。本文借鉴方法，独立编写代码。[论文](https://arxiv.org/abs/2410.23536) · [全文](https://arxiv.org/html/2410.23536v1) · [许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

原文第 2 至 4 节以持有期复合收益构建经验分布，在凸交易成本和正财富条件下求 1-Wasserstein 球内最坏期望对数增长，再通过对偶和收益支持集的极点构造有限凸近似。实证使用 2022 年初至 2024 年初的 Yahoo Finance 复权收盘价及一个月期美国国债收益率，以 2022 年末标普 500 市值前十为股票池。作者逐月滚动，以一个月日线估计几何布朗运动并模拟 1,000 组收益，得到下月持有权重。原文的成本研究仅向风险资产计费，以零成本 SPY 为基准，并用月度路径评估风险。2022 年末名单回用于当年是原文样本的事后选择。

本策略保留月度再平衡、持有期复合收益、做多约束和含成本的最坏情景对数目标。用最近 252 个交易日内的重叠 21 日历史总回报代替布朗运动模拟。对股票 ETF 情景施加一个共同的椭球回报偏移，BIL 收益不参与偏移。将股票 ETF 情景协方差记为 `Σ`，偏移半径 `ρ` 以情景标准差为单位，持仓权重为 `w`。最坏偏移将每个情景的组合收益降低 `ρ √(w_rᵀΣw_r)`，其中 `w_r` 是股票 ETF 权重。优化器将这一项和单边综合费率乘以相对当前漂移权重的 L1 换手从情景财富倍数中扣除，再求最大平均对数增长。协方差范数用极小的数值平滑处理。该简化只覆盖共同平移造成的分布误设，原文 Wasserstein 半径与这里的 `ρ` 量纲和含义不同。单只股票 ETF 的目标上限为 35%，BIL 上限为 100%，剩余可为零息现金。SciPy SLSQP 求解，失败时停止并显示原因。

## 开源同类实现

原论文官方复现 `none found`。检索了论文与作者主页、GitHub、PyPI、教程、复现包及量化研究笔记本，使用了 `"2410.23536" github Hsieh`, `"Cost-Sensitive Distributionally Robust Log-Optimal Portfolio" replication`, `"Wasserstein-Kelly" portfolio GitHub`, `Wasserstein robust portfolio optimization PyPI` 和 `site:quantconnect.com OR site:quantopian.com Wasserstein Kelly portfolio notebook`。

- **skfolio，BSD-3-Clause。** 阅读 `DistributionallyRobustCVaR.fit` 的情景输入、权重约束和半径惩罚。借鉴将样本矩阵按持有期单位输入优化器的做法。该实现用 Wasserstein 对偶处理分段线性 CVaR，本策略对椭球平移后的情景使用对数效用，并自行实现优化和滚动回测。未移植源码或示例数据。[源代码](https://github.com/skfolio/skfolio/blob/main/src/skfolio/optimization/convex/_distributionally_robust.py) · [PyPI](https://pypi.org/project/skfolio/)
- **Cvxportfolio，GPL-3.0-or-later（所读模块）。** 阅读 `MarketSimulator.simulate` 对当期价格定量、以成交金额计费、随后应用回报的顺序。采用单独计算成交的思路，用开盘前后两段价格比、固定 bps 和现金限额模拟成交。未移植源码、模型或示例数据。[源代码](https://github.com/cvxgrp/cvxportfolio/blob/master/cvxportfolio/simulator.py) · [PyPI](https://pypi.org/project/cvxportfolio/)

## 数据和回测口径

- 数据来自 Yahoo Finance 的公开日线与公司行动，通过 yfinance（Apache-2.0）获取。缓存保存 yfinance 返回的完整表，按原列和精度序列化为 CSV，首行记录 UTC 获取时间。Yahoo 图表接口的传输格式是 JSON。网络只用于首次获取，之后可用同一快照重跑。[Yahoo Finance](https://finance.yahoo.com/) · [yfinance](https://github.com/ranaroussi/yfinance)
- 股票池采用 1998 年首批九只行业 ETF（XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY）。BIL 既作为可配置的短债 ETF，又为超额夏普提供日总回报基准。SPY 为买入持有基准，首个开盘建仓，按总回报计算，费用为零。[行业 ETF 历史](https://www.sec.gov/files/divisions/investment/noaction/1999/selectsectorspdr050699.pdf)
- 自 2011-09-01 提取预热数据。评估区间为 2013-01-01 至 2025-12-31，实际端点取交易日。样本内截止 2020 年末，样本外自 2021-01-01 起。期初从现金建仓，样本外延续样本内的模拟持仓，不在分界日重置。
- 月末收盘后计算目标，默认下一交易日即次月首个交易日开盘成交。先按开盘价给原持仓估值，卖出后以现金和扣费后的卖出收入为限买入。采用碎股，低于设定权重阈值的交易不成交。佣金 8 bps，滑点 2 bps，对 ETF 双向成交金额收取，含 BIL。未投现金不计息。换手按买卖金额总和除以开盘成交前组合价值并年化，交易次数逐资产计数。
- `auto_adjust=False` 返回 Yahoo 拆分调整的 `Open` 和 `Close`。历史总回报由收盘价和当日每份现金分配计算。回测按前一日持仓确认除息日分配，收盘才计入策略现金。SPY 基准和超额夏普的 BIL 参考序列按当日收盘再投资口径计算。

## 单命令运行与稳健性

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

命令在 Linux 环境下设有 14 分钟运行限时。

共运行 `PARAM_COMBOS_TRIED: 6`。默认规格覆盖全区间。五项替代规格只运行样本内，分别将 `ρ=0.25` 改为 `0.15`、`0.35`，将窗口从 252 日改为 189 日、315 日，以及将佣金和滑点分别提高到 16 bps、4 bps。默认规格在查看结果前固定，所有替代规格独立从初始现金开始，输出仅作敏感性诊断。

## 前视自检

- **信号滞后**。目标只读取信号日及以前的收益情景和收盘权重。成交用延后交易日开盘价和该时点可用资金，成交日收盘价仅在成交后估值并供未来信号使用。
- **资料可得时间**。价格与公司行动在信号日收盘后进入历史窗口。BIL 用市场价格与现金分配计算，无宏观数据发布时间假设。当日分配在收盘时计入现金，不能为当日开盘买入提供资金。
- **拆分和复权**。开盘定量依靠供应商同一拆分基准的开盘价与前收盘价之比。信号也只用比值，未来拆分对历史价格和同期每份分配的同比例缩放会抵消。没有将拆分事件重复乘入收益，也没有在成交时用 `Adj Close / Close` 调整开盘价。
- **样本隔离**。每次只估计当时的滚动情景和协方差。样本外沿用同一公式与默认参数，替代配置只看分界前的原始行情和结果。

## 已知缺陷与局限

- 无独立非作者审查
- ETF 名单为事后固定的已存续产品，虽在样本前已成立，仍有幸存者及产品选择偏差。行业边界、成分和再分类随历史变化，首批九只不覆盖后来新增的全部独立行业。
- 分界为回顾性选取。样本外段不是事先锁定的前瞻实验。单一美国市场和单次时间切分无法区分长期稳健性与特定历史环境。
- 只压力测试与历史协方差一致的共同风险资产回报平移。重叠情景高度相关，波动和相关性估计会受异常值和市场状态变化影响。半径、持有期和权重上限均为研究设定。未复现原文的 Wasserstein 对偶、极点支持集、存续性定理、GBM 模拟与股票池。没有单独估计超出历史范围的尾部损失。
- 开盘同时成交、碎股、即时卖出款可用、固定滑点、现金零息和除息日收盘入账均为简化。模型未覆盖竞价容量、价差变化、部分成交、结算延迟、派息日和税费。BIL 承担价格波动、费用和流动性风险，SPY 基准没有扣成交成本。
- Yahoo 日线和公司行动为回溯快照，可能被修订。交易日历来自报价日期，全池同日缺失时可能被当作休市。拆分标准化和特殊公司行动依赖供应商处理，例如 XLF 在 2016 年的地产资产分离以调整因子延续价格序列，模拟未单独分配新基金份额。公共行情的历史深度、可获得性和发布许可受供应商条款限制。

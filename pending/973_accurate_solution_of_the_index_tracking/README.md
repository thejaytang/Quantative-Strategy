# 973_accurate_solution_of_the_index_tracking

研究项目 JOB-20261125-quant-strategy-burn，候选 C370，已回测，待审。

## 思路与出处

用少量美国行业 ETF 复制 SPY 的总回报。每月用滚动历史衡量行业 ETF 的组合能否贴近 SPY，同时限制组合规模。策略追求较小的跟踪误差。

Accurate solution of the Index Tracking problem with a hybrid simulated annealing algorithm — Álvaro Rubio-García, Samuel Fernández-Lorenzo, Juan José García-Ripoll, Diego Porras，2023，CC BY 4.0。[arXiv 原文](https://arxiv.org/abs/2303.13282) · [全文](https://arxiv.org/pdf/2303.13282)

论文第 II–V 节使用 Yahoo Finance 的 2008 年初至 2022 年 2 月日收盘价，保留在整个区间一直属于标普 500 的 433 只股票，在 2011–2018 年进行评估。作者先用两年股价拟合 `^GSPC` 的代理权重，再以两年日收益估计指数与组合的跟踪误差。论文的一年期实验在每月再平衡前一日求解，并从多个历史窗口起点重复。作者指出，样本内继续搜索带来的改善可能被样本外市场噪声抵消，跟踪难度也会随市场冲击变化。

本实现沿用两年回看与指数权重衰减、约束组合规模的离散换入换出、Metropolis 接受规则、对子集求解全投资纯多头凸二次规划，以及月度再平衡。将 SPY 的日总回报直接作为目标，用指数加权的日超额收益协方差衡量跟踪误差。半衰期和回看期均为 504 个交易日，最多持有 10 只 ETF。采用两个起点和固定步数的几何降温，使用 SciPy SLSQP 求解权重。论文的成分股与代理权重估计、Julia/Cython 求解器、专用降温参数、大规模独立重复和多起点一年期统计实验均未复刻。

## 开源同类实现

- **skfolio BenchmarkTracker（BSD-3-Clause）**。阅读了基准跟踪器源代码，采用同一思路，将基准收益从各资产收益中扣除后优化跟踪波动。这里独立编写指数加权估计、离散换入换出与开盘成交模拟。 [GitHub](https://github.com/skfolio/skfolio) · [源代码](https://skfolio.org/_modules/skfolio/optimization/convex/_benchmark_tracker.html) · [PyPI](https://pypi.org/project/skfolio/)
- **sparseIndexTracking（GPL-3.0）**。阅读了 R 实现及示例，参考稀疏选券与长仓预算相结合的思路。该包用连续稀疏惩罚和迭代代理函数。本实现用固定的子集规模上限和退火交换，成交独立模拟。 [GitHub](https://github.com/dppalomar/sparseIndexTracking) · [R 源代码](https://raw.githubusercontent.com/dppalomar/sparseIndexTracking/master/R/spIndexTrack.R)
- **Portfolio Optimization 第 13 章 Python 教程（该页面代码许可未查明）**。仅阅读了前推评估与跟踪误差的示例。本实现以月度收盘为信息截止点，且模拟开盘成交、费用和现金。 [教程](https://portfoliooptimizationbook.com/python-code/python-index-tracking.html)
- **QuantConnect Sparse Optimization（该文档示例许可未查明）**。仅查阅了季度稀疏跟踪示例，用于对照再平衡频率和目标函数。 [研究文档](https://www.quantconnect.com/docs/v2/research-environment/applying-research/sparse-optimization)

以上材料仅用于研究思路，未复制代码、数据或结果。以论文完整标题、`2303.13282 hybrid simulated annealing code replication`、`Inspiration-Q index tracking GitHub` 和 `sparse index tracking Quantopian notebook` 搜索作者实现、复制包和研究笔记，未找到该论文的公开作者实现或对应的 Quantopian 笔记。

## 数据、样本与执行

- **数据**。Yahoo Finance 经 yfinance 提供日开收盘和公司行动。使用两组完整的 11 只行业 ETF，即 Select Sector SPDR 和对应的 Vanguard 美国行业系列。两组名单在研究期之前已有共同公开记录。基准为 SPY，超额 Sharpe 的现金收益代理为 BIL。缓存保存 yfinance 原始返回表的 CSV 字节和 UTC 下载时间。 [样本前行业名单](https://finance.yahoo.com/news/sector-sector-p-500-etfs-210000203.html) · [Yahoo Finance 历史行情](https://finance.yahoo.com/quote/SPY/history/)
- **日期**。2019 年初开始取数并预热。回测从 2022-01-03 到 2025-12-31。IS 截至 2023-12-29，OOS 从 2024-01-02 开始。两期为同一条连续模拟路径，OOS 接续既有仓位。参数预先固定，每次只滚动估计过去数据。
- **信号和成交**。每月第一个交易日之前的最后一个收盘计算目标权重。默认在下一个交易日开盘按开盘价格估值和确定交易量，随后才计入当日开盘至收盘回报。每边名义成交额收取 2 bps 费用和 3 bps 滑点。先计入卖出所得，再用扣除摩擦后的可用资金买入。模拟使用可分割份额和非负现金，现金余额不计息。SPY 从同一首日开盘开始买入持有，基准收益为未扣模拟成交摩擦的总回报。
- **价格口径**。使用 Yahoo 的拆股调整开收盘。现金分红及资本利得分配按除息日开盘即时再投资计入隔夜段。开盘估值只需前收盘、当日开盘及已生效的除息事件，盘中只用当日收盘与开盘的比值。策略输入没有延迟发布的财务或宏观数据，BIL 仅用于事后计算超额 Sharpe。
- **统计口径**。换手是买卖名义金额之和除以成交前组合价值，再按交易日年化，包含首次建仓。每只 ETF 的一笔净买入或净卖出计为一笔成交。跟踪误差是策略与 SPY 每日净收益差的样本标准差，年化时乘以 `sqrt(252)`。

## 运行与稳健性

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

默认共运行 6 组参数，含 1 组正式配置和 5 组仅限 IS 的稳健性方案。分别测试持仓上限 9 和 11、半衰期 378 和 630 个交易日，以及每边费用和滑点升至 5 和 8 bps。改动逐项进行。参数固定后按同一配置报告 IS、OOS、全期和 SPY 基准，稳健性仅在 IS 报告。

前视自查覆盖月度信号的信息截止、下一交易日开盘定量、除息事件的生效日、拆股调整，以及 IS 内的参数敏感性。历史基金身份与分红事件的供应商修订风险见下文。

## 已知缺陷与局限

- 无独立非作者审查
- 两个基金系列在研究时回顾性地选定并固定。虽然所有基金在样本初期均已上市且名单有样本前记录，但这不是历史时点的标普 500 成分股档案，也无法消除基金系列选择或 ETF 存续偏差。Vanguard 行业基金覆盖的股票范围与标普 500 不同，行业和成分会变动。
- IS/OOS 是对既有历史的回顾性切分，OOS 并非预注册或实盘前瞻样本。仅覆盖两个各约两年的区间。没有对多个独立时期和市场做外部重复。
- 按开盘价和固定比例摩擦模拟成交，假定同一次卖出和买入可使用相同开盘时点的资金。未模拟价差随流动性波动、市场冲击、部分成交、整数份额、结算、税费或支付日现金等待。除息日即时再投资可能比实际到账早。
- Yahoo 历史行情和公司行动可修订，拆股和分配依赖其供应商记录。代码使用可以抵消共同拆股比例的同标的价格比值，无法覆盖错漏数据的影响。
- 退火次数有限，无法保证全局最优。本文直接追踪 SPY 总回报，省略论文的成分股池、指数价格拟合及代理权重估计。指数加权跟踪方差不惩罚持续收益偏离，优化器也不显式抑制换手或行业集中。制度变化、市场冲击与费用可能扩大实际跟踪差异。 [原论文](https://arxiv.org/abs/2303.13282)


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

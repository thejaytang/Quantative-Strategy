# 709 稀疏行业组合跟踪标普 500

已回测。研究结果待审。

## 策略与来源

Sparse Index Tracking: Simultaneous Asset Selection and Capital Allocation via $\ell_0$-Constrained Portfolio，Eisuke Yamagata、Shunsuke Ono，2023（arXiv 首次提交，本文参考其 2024 修订版）。[arXiv](https://arxiv.org/abs/2309.10152) · [论文全文](https://arxiv.org/pdf/2309.10152)

每季用截至信号日的最近 200 个交易日的收盘到收盘总收益，拟合一个尽量复制 SPY 的行业 ETF 组合。目标函数是组合与 SPY 每日收益差的平方均值（论文的 ETE）。权重只做多、合计为 1，目标组合最多持有 6 只 ETF，单只目标权重上限为 \(4/K\)。持有期间权重随行情漂移。

论文在标普 500（2012 年 9 月至 2022 年 8 月）与 Russell 3000（2010 年 1 月至 2019 年 12 月）上使用复权收盘价和 200 日训练、100 日持有的滚动分段。修订版剔除未覆盖完整期间的个股，候选池分别剩 463 和 1,624 只股票。论文分别研究持仓稀疏和换仓笔数稀疏，比较 ETE 与下行损失，并用原始–对偶分裂求解。作者指出非凸算法缺乏一般收敛保证，对初始化敏感，且只约束换仓笔数会使持仓逐期增多。

本策略实现论文的持仓稀疏 ETE 模型。行业池仅有 11 只 ETF，因此逐一枚举所有 \(K\) 元子集，并用 SciPy SLSQP 在各子集内求解带预算和上下限的凸二次问题。子集内允许零权重，所以同时覆盖持仓数小于 \(K\) 的组合。以训练窗口内损失最低的解同时确定标的与权重，数值精度受子问题求解容差约束。换仓改为每自然季度一次，使用行业 ETF 和 SPY 代理原文的成分股和指数，并采用按金额收费的模拟。

## 开源同类实现

- **sparseIndexTracking（GPL-3.0）**。阅读 Benidis 与 Palomar 的 `spIndexTrack` 源码。它对 ETE 加对数和稀疏惩罚，并逐层改变近似参数后进行主化最小化。它与论文共享跟踪误差和个别权重上限的处理。本实现保留论文的硬性数量上限，枚举子集。 [GitHub](https://github.com/dppalomar/sparseIndexTracking) · [R 源码](https://raw.githubusercontent.com/dppalomar/sparseIndexTracking/master/R/spIndexTrack.R)
- **skfolio（BSD-3-Clause，PyPI）**。阅读 `BenchmarkTracker` 源码，参考其在权重和为 1 时将基准收益先从各资产收益中扣除的等价写法。skfolio 默认优化主动收益标准差，本实现优化未去均值的二阶矩，保留论文对持续跟踪偏离的惩罚。 [GitHub](https://github.com/skfolio/skfolio) · [PyPI](https://pypi.org/project/skfolio/) · [实现源码](https://skfolio.org/_modules/skfolio/optimization/convex/_benchmark_tracker.html)
- **Portfolio Replication**。阅读硬阈值投影梯度、贪心和 NNLS 的 Python 实现，比较了先筛选再归一化与直接约束权重的区别。本实现直接求解预算约束，完整搜索小规模行业池。仓库未标注许可证，只作比较。 [GitHub](https://github.com/n0xet3rnal/portfolio-replication) · [实现源码](https://github.com/n0xet3rnal/portfolio-replication/blob/main/methods.py)
- **QuantConnect Sparse Optimization**。教程以日期标记 ETF 成分快照，并针对 QQQ 使用 Huber 下行损失。它提供了资产池时点的对照。本策略使用样本前公开的整组行业 ETF，并使用对称 ETE。 [QuantConnect](https://www.quantconnect.com/docs/v2/research-environment/applying-research/sparse-optimization)

在 arXiv、作者实验室出版列表、GitHub、PyPI 及 QuantConnect／Quantopian 风格教程中检索了 `2309.10152`、`Yamagata Ono sparse index tracking source code`、`sparse index tracking cardinality replication`。未找到目标论文的官方实现。本实现独立编写，公开项目只作方法参考。 [作者实验室出版列表](https://www.mdi.comp.isct.ac.jp/publications)

## 数据与样本

- 资产池为 2018 年 9 月 24 日公开文件所列的全部 11 只 Select Sector SPDR 行业 ETF，名单在预热前固定。SPY 为跟踪目标及买入持有对照，BIL 为超额 Sharpe 的短期国债收益代理。每日开盘、收盘、现金分配和拆股来自 Yahoo Finance，经 yfinance 获取，缓存于 `./data_cache/`。 [2018 年 SEC 文件](https://www.sec.gov/Archives/edgar/data/1064641/000119312518280145/d541977d497.htm)
- 行情范围为 2018-10-01 至 2025-12-31。样本内为 2020-01-02 至 2022-12-30，样本外为 2023-01-03 至 2025-12-31。进入样本外时延续样本内期末的仓位、现金及未到账分配。
- 固定名单避免用今天的标普成分股回填历史，也未以事后完整行情筛除行业基金。行业基金本身随各自指数调整成分，因此结果反映这一组基金的历史表现，无法推及退市个股或历史成分股复制。

## 成交、复权与前视自查

- **信号滞后与发布时间。** 季末收盘后，以连续 200 日已完成的总收益计算权重，下一交易日开盘使用当时的开盘价和现金计算份额。首笔以样本起始日前一交易日收盘为信号。组合先承受旧仓的隔夜涨跌，成交后的份额才参与当日盘中涨跌。信号只依赖收盘行情与截至当日的除息事件，无需财报或宏观发布数据。BIL 当日收益仅用于事后统计。
- **拆股与分配。** yfinance 使用 `auto_adjust=False`，Yahoo 的 Open 和 Close 在同一拆股调整尺度上，份额使用同一尺度，现金分配另计。信号使用 `(当日收盘 + 现金分配) / 上一收盘 − 1`，价格和每份分配的共同缩放在收益率中抵消。估值在除息日收盘确认原有份额获得的股息及资本利得分配，按固定 30 个自然日模拟到账，到账之前无法用于成交。SPY 对照从首笔开盘买入并计入摩擦，之后按每日总收益再投资分配。Yahoo 的历史更正仍可能改变输入。 [yfinance 行情实现](https://github.com/ranaroussi/yfinance/blob/main/yfinance/scrapers/history.py)
- **交易摩擦及现金。** 默认每边 2 bps 手续费、3 bps 滑点。模拟买入价为开盘价上浮滑点，卖出价下调滑点，手续费按滑点后的成交额计。允许碎股。以可用现金加扣费后的卖出款约束买款，并等比例调整全部目标金额。未投入的现金不计息。
- **样本隔离。** 默认参数与敏感性组合固定于配置。敏感性只读取样本内截止日之前的数据，样本外只按相同规则滚动拟合历史窗口。脚本以截断行情独立重跑默认样本内路径，要求它与全样本的样本内逐日结果完全一致，并检查每笔换仓的信号滞后与现金余额。

## 稳健性、指标与风险

实际运行 5 组不同配置（`PARAM_COMBOS_TRIED: 5`）。除默认配置外，分别把持仓上限改为 5 和 7、回看窗口改为 252 日，以及把手续费和滑点分别提高到每边 6 和 9 bps。四组变体只在 IS 执行，IS 独立重跑沿用默认参数。正式输出采用默认配置。

年化指标按 252 个交易日计算，换手率为买卖开盘名义金额之和除以换仓前可投入资金，再对统计期年化。每个换仓日对每只有非零净成交的 ETF 记一笔。跟踪误差是相对 SPY 的每日收益差的年化标准差，另行输出。

行业截断会形成结构性偏离，市场或行业权重重构时近 200 日拟合关系可能失效。行业 ETF 引入自身管理费及跟踪偏差。开盘成交、碎股份额、固定交易摩擦和分配到账假设是模拟口径，实际开盘流动性、冲击成本和分配支付日可能有差异。

在本目录执行以下命令即可重跑。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

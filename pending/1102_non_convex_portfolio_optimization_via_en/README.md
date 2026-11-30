# 1102 非凸组合优化与指数跟踪

研究状态为已回测，待复核。

## 论文和策略思路

Non-Convex Portfolio Optimization via Energy-Based Models: A Comparative Analysis Using the Thermodynamic HypergRaphical Model Library (THRML) for Index Tracking。Javier Mancilla, Theodoros D. Bouloumis, Frederic Goguikian（2026）。论文采用 arXiv 非独占分发许可。 [论文](https://arxiv.org/abs/2601.07792)

论文用 Yahoo Finance 的拆分和分配调整日线，在 100 只美国大盘股中选出 30 只，等权跟踪标普 500 价格指数，按季再平衡。研究用 2010–2022 年训练，2023–2025 年测试。作者以个股与指数的相关性及贝塔偏离、跳过最近一个月的动量、成交量构建线性评分，对高相关股票对施加随 VIX 变化的能量惩罚，再通过 THRML 在 GPU 上分块采样。入选频率经过行业筛选后决定等权头寸。 [论文方法、样本与实验配置](https://arxiv.org/html/2601.07792v1)

本实现以 SPY 的总回报代理标普 500，并在两家发行人的 18 只美国行业 ETF 中选 8 只。每个季末用最近 252 个交易日估计跟踪质量 `corr × exp(−|β−1|)`、剔除最后 21 日的平均日收益，以及最近 21 日相对于此前 231 日的日均成交量。后两项做截面极差归一化，默认权重分别为 3、1、1.5。相对成交量替代了论文的绝对股数成交量，避免将不同基金的股数规模直接相比。

能量由负的评分和入选标的之间的配对相关项组成，相应使用论文算法给出的缩放系数 4。相关项仅保留绝对相关系数超过 0.5 的配对。VIX 上升时，指数衰减函数下调耦合强度，并将其限在 0.1 至 0.8。二元状态的能量符号按论文描述的经济含义设定，高评分降低能量，正相关配对增加能量。CPU 上的八条固定基数 Gibbs 链每次更新一对已选和未选标的，按温度累积入选频率。排序后先覆盖至少六个行业，再补齐名额，单行业最多占入选标的数的四分之一，向下取整。最终组合等权。当前使用较短的退火和采样计划，参数见 `config.yaml`。

## 开源同类实现

- THRML 官方库和 PyPI 同名包，Apache-2.0。阅读了 Ising 模型与采样布局代码及官方自旋教程。教程通过图着色构造可同时更新的独立块。本实现沿用按局部能量差构造 Gibbs 条件概率的思路，在 CPU 上逐对更新并保持固定基数，独立编写采样代码。 [GitHub](https://github.com/extropic-ai/thrml) · [模型代码](https://raw.githubusercontent.com/extropic-ai/thrml/main/thrml/models/ising.py) · [教程](https://docs.thrml.ai/en/latest/02_spin_models.html) · [PyPI](https://pypi.org/project/thrml/)
- `sparseIndexTracking`，GPL-3.0。阅读了 `spIndexTrack` 的目标函数、训练和测试示例，以及连续权重稀疏惩罚的迭代实现。参考了按时间划分训练与评估、按基准相对收益衡量跟踪误差的做法。本实现用固定基数采样和等权分配，未使用包中的代码或数据。 [GitHub](https://github.com/dppalomar/sparseIndexTracking) · [实现代码](https://raw.githubusercontent.com/dppalomar/sparseIndexTracking/master/R/spIndexTrack.R) · [CRAN 教程](https://cran.r-project.org/web/packages/sparseIndexTracking/vignettes/SparseIndexTracking.html)
- QuantConnect 的稀疏优化研究教程，仅供阅读，页面未标明示例代码的许可证。教程展示了从指定日期的成分股文件构建样本的方式。本实现使用样本前已有报价的行业 ETF，并独立实现成交模拟。 [研究教程](https://www.quantconnect.com/docs/v2/research-environment/applying-research/sparse-optimization)
- 未找到该论文作者开放的完整实验代码。检索词包括 `2601.07792 GitHub code`、`Mancilla THRML index tracking GitHub implementation`、`THRML Ising Gibbs tutorial PyPI` 和 `sparse index tracking open source replication QuantConnect`。

## 数据、执行和时间检查

- 数据为 Yahoo Finance 经 `yfinance` 下载的公开日线。行业池由最早一批九只 Select Sector SPDR 和相同领域的九只 Vanguard 行业 ETF 组成，清单固定在配置中。SPY 为基准，BIL 为超额夏普的参考序列，`^VIX` 为波动状态变量。数据从 2008-10-01 开始预热。IS 的交易日为 2010-01-04 至 2022-12-30，OOS 为 2023-01-03 至 2025-12-31，头寸跨分界延续。 [Yahoo Finance](https://finance.yahoo.com/)
- 信号滞后。每季度第一个交易日的开盘执行上季度最后一个交易日收盘形成的信号。调整前先用当日开盘价计算原有头寸的价值，再按开盘价分配目标头寸。成交日收盘只用于估值和以后的信号。每笔买卖按本金计 10 个基点成本和 5 个基点滑点，开盘求解时预留两项费用。允许模拟碎股、按统一费率即时结算，现金保持非负且不计息。SPY 在样本首个开盘买入并持有，同样计入初始买入成本。
- 数据可得性。收益、贝塔、相关性、动量和相对成交量只使用信号日收盘及之前的记录。VIX 额外滞后一个交易日，用于避开所用日终值与 ETF 收盘时点不一致的问题。BIL 仅用于事后衡量超额回报，策略信号不读取 BIL。 [Cboe 对 VIX 发布时段的说明](https://datashop.cboe.com/faqs)
- 拆分与分配。用 `auto_adjust=True` 的复权开收盘价比值分别计量隔夜和日内回报。样本日之后的统一复权倍数在同一标的的历史价格比值中相消。相对成交量也以同标的历史量作分母，统一的股数缩放倍数相消。原始 yfinance 返回表在计算前按原表序列化为 CSV 字节并缓存，首行记录 UTC 抓取时间。
- IS/OOS 隔离。官方配置预先固定，每次滚动估计仅使用当时已知窗口。稳健性候选只在 IS 运行，官方配置不按敏感性结果替换。程序输出 IS/OOS/全期指标、SPY 基准和相对 SPY 的年化跟踪误差。换手率按双边成交本金除以调仓前开盘组合价值年化，成交次数按有实际模拟成交的标的逐日累计。
- 时间检查已在本次数据快照上执行。截去 OOS 数据后，所有 IS 目标权重保持一致。改变首个 OOS 成交日的收盘价，当天开盘的成交额、成交次数和现金均保持一致。复核了 VIX 日期偏移，并对统一缩放调整前历史价格及成交量的情况检查了能量项。

## 稳健性和运行

共运行 6 种参数组合。一次为官方配置，其余五次只在 IS 运行，分别把入选数改为 7 和 9，把基础耦合改为 0.4 和 0.6，或将单边成本和滑点提高到 20 和 10 个基点。每次只改一项设定或一组执行成本。指标以脚本输出为准。

在本策略目录执行以下命令。首次运行下载数据，后续运行读取 `data_cache/` 中同一配置对应的原始快照。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 已知缺陷与局限

- 无独立非作者审查
- 行业池是回顾性设定的窄范围固定产品池。基金在样本开始前已出现在价格数据中，清单仍然集中于持续存在的产品，缺少当时已上市但后来关闭或更名的同类基金，也未覆盖随后拆出的行业。样本仍有幸存者偏差及行业代表性局限。基金底层覆盖范围、所跟踪指数和行业边界会变动，固定分组无法反映所有变化及交叉持仓。
- OOS 是对已结束历史时期的分割，与论文分界相同。三年 OOS 和有限的季度调仓次数无法覆盖所有波动环境，稳健性只考察有限的样本内参数变化。本策略仍承受美国股票整体下跌、行业集中及跨期相关性变化的风险。
- Yahoo Finance 是回顾性快照，报价、分配、拆分、成交量和 VIX 历史值可能被供应商修订。价格比值和同标的相对成交量消除了统一缩放，供应商的非均匀修订仍可能改变信号或收益。本研究也无法重建当时接收每日报价的准确时间。
- 开盘成交使用复权开盘价的收益比例和固定滑点代理，模拟碎股、统一价格、即时结算与连续资金利用。费用无法反映交易规模、盘口深度、部分成交、开盘拍卖、税费和大额指令冲击。分配通过总回报复权隐含处理，省略了实际现金分配到账时间和再投资约束。
- 本实现采用行业 ETF、SPY、相对成交量和 252 日滚动估计，论文使用个股、标普 500 价格指数和绝对成交量。相对成交量反映交易活跃度变化，无法直接衡量不同基金的市场深度。论文用 GPU 分块 Gibbs 及较长采样计划，本实现用较短的 CPU 双变量更新。有限采样及行业后筛选可能使最终子集偏离能量最低的组合。ETF 相关结构和等权规则可能产生持续行业偏离，评分也没有直接最小化组合跟踪误差。
- 本研究只报告自身的公开数据回测及 SPY 基准，未复现论文的五类优化基线、显著性检验或样本结论。 [论文讨论与局限](https://arxiv.org/html/2601.07792v1#S6.SS4)

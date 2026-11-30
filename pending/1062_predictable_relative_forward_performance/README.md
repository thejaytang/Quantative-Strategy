# 1062_predictable_relative_forward_performance

## 论文与策略

Predictable Relative Forward Performance Processes: Multi-Agent and Mean Field Games for Portfolio Management — Gechun Liang, Moris S. Strub, Yuwei Wang, 2023. [候选原文](https://arxiv.org/abs/2311.04841)

初稿第 2–4 节在离散时间中研究各自持有一只股票和无息债券的投资者。各股票在共同市场状态下的上涨概率不同。投资者对自身财富减去竞争权重乘以群体平均财富后的结果使用指数效用（CARA）。有限群体模型先求个人最优响应，再求联立响应的不动点。初稿第 6 节以 10,000 名模拟投资者改变竞争权重、风险厌恶、收益、波动率、偏度和相关性，采用假设参数，没有历史行情样本或实盘成交假设。作者在固定其他变量的数值场景中观察到，收益偏度绝对值增大时，风险头寸可以下降。初稿为 CC BY 4.0，2026 年修订版使用 arXiv 非独占分发许可。 [2023 初稿全文](https://arxiv.org/pdf/2311.04841v1) · [修订全文](https://arxiv.org/pdf/2311.04841) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [arXiv 许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

每个行业 ETF 对应一名模拟投资者。每月以相等的初始资本计算九名投资者的配置，每人可将零至全部份额投向对应行业，其余投向 BIL。用以 BIL 为计价基准的 21 个交易日总回报计算相对效用。每位投资者扣除含自身在内的平均收益的 40%，风险厌恶系数为 3，沿用论文中代表性投资者的设定。求出各投资者约束下的最优响应不动点后，将九人的权重等额汇总成一个组合。

每次估计使用最近 252 个已完成的 21 日联合收益情景。以同期 SPY 总回报正负标记共同状态，以各情景起点当时可知的 VIX 高低估计下期上涨状态的概率，再以该概率重新分配历史联合情景的权重。条件概率向无条件频率收缩，先验权重等于 21 条观测。用经验情景取代二项分布，将收益的非对称和尾部直接纳入指数效用。VIX 阈值为 20，以公开行情代理候选中的宏观状态，避免使用可能回填修订的宏观历史值。实现限于单期约束下的有限群体配置，省去论文的前向效用递推、均值场极限和可卖空设定。

## 开源同类实现

未检索到该论文的直接复现。检索了论文页、作者版本、GitHub、PyPI 和研究笔记本，使用 `2311.04841 GitHub code replication`、`Predictable Relative Forward Performance Python notebook`、`CARA portfolio Gaussian mixture rolling backtest` 和 `QuantConnect portfolio skewness exponential utility`。

- OptimalPortfolios 的 CARA 求解器（MIT）展示了按调仓日期截取滚动窗口，用条件分布计算期望指数效用。这里独立编写行业间最优响应，直接用联合经验情景，并明确把收盘估计与下一交易日开盘分开。 [求解器](https://github.com/ArturSepp/OptimalPortfolios/blob/main/src/optimalportfolios/optimization/general/carra_mixture.py) · [MIT 许可](https://github.com/ArturSepp/OptimalPortfolios/blob/main/LICENSE.txt) · [PyPI](https://pypi.org/project/optimalportfolios/)
- Stanford CVX Group 的 `exp_util_gm_portfolio_opt`（仓库未标明代码许可）展示了以 log-sum-exp 表达指数效用和构造稳健目标的方法。这里只参考数学思路，用各投资者的一维最优响应求根，保留相对效用中的同情景竞争收益。实现和数据均独立生成。 [参考仓库](https://github.com/cvxgrp/exp_util_gm_portfolio_opt)

## 数据与回测口径

- 通过 yfinance 下载 Yahoo Finance 日线。行业池为 XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY。BIL 是防御资产和超额夏普的比较对象。SPY 用于给情景标记状态，也用于独立的买入持有基准。`^VIX` 仅用于预测状态。 [数据源](https://finance.yahoo.com/) · [VIX](https://finance.yahoo.com/quote/%5EVIX/)
- 从 2008 年读取预热行情。样本内为 2010-01-04 至 2018-12-31，样本外为 2019-01-02 至 2025-12-31。样本外承接样本内期末头寸。历史模拟按固定参数向前滚动更新估计。
- 默认使用月末最后一个交易日收盘的信号，在次月首个交易日开盘调仓。VIX 延迟一个交易日后进入信号，历史情景按起点可用的 VIX 分类。估计只接收当时已结束的情景。
- 使用 yfinance `auto_adjust=True` 的股息和拆股调整开收盘，以价格比值计算组合涨跌。按开盘估算组合市值和各 ETF 的成交额，先为费用预留资金，再确定新的资产金额。每笔单边成交按名义金额收取 5 bp 费用与 5 bp 滑点，组合无需借入现金。SPY 基准在样本首日开盘买入，使用同一成本口径。
- 总回报与回撤按每日收盘组合价值计算，包含成交成本。CAGR 和波动率按每年 252 个交易日折算。换手按各笔成交绝对金额占当日开盘组合价值的比重求和并年化。成交笔数按有实际名义变动的 ETF 方向计数。
- `data_cache/` 保存 yfinance 返回表的原样 CSV 序列化，首行记录 UTC 抓取时间，用于重复运行。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视自检

- `PARAM_COMBOS_TRIED: 7`。包括正式规格和六个样本内对照。分别将竞争权重改为 0.3、0.5 与 0，将窗口改为 189 与 315 个交易日，另将费用和滑点各加倍。对照只运行到样本内截止日。正式规格保留预先设定的参数。
- 信号与成交。月初开盘只能使用至少前一交易日收盘的数据。成交量由开盘可用价值与目标权重决定，成交当日收盘只用于估值。
- 数据发布时间。VIX 使用上一交易日数据，历史状态预测使用情景起点当时已知的值。数据源只使用日线市场行情，没有需要按统计发布日对齐的宏观序列。
- 拆股与股息。调整价格只通过同只 ETF 的价格比值影响估计和模拟。后续拆股或分红对两端共同的缩放因子在比值中抵消，未使用绝对调整价格作选股或数量筛选。
- 样本内外分离。对照输入在样本内日期处截断。正式规格的各期概率和情景权重只使用信号当时的数据，样本外允许按既定规则滚动学习。
- 用默认规格比较完整历史与截断历史的样本内路径，逐日结果一致。扰动成交日收盘与当时尚不可用的 VIX 后，开盘权重与成交额保持一致。对单只 ETF 的历史开收盘统一缩放后，样本内结果一致。逐次核对了开盘成交后的现金与成本守恒。

## 已知缺陷与局限

- 无独立非作者审查
- 行业池是事后固定的现存 ETF 集合，存在基金存续与选样偏差。行业重分类和指数成分变化也会改变暴露。SPY 和行业配置的风险暴露不同，基准差异会混合择时、行业选择与 BIL 配置的影响。
- 样本切分是回顾性的。部分样本外时期早于论文发布。相邻 21 日情景高度重叠，独立观测较少，VIX 条件分组可能很小。历史频率、相关性和尾部形态可能发生变化。
- 经验联合情景省略论文的条件二项结构。单期相对效用保留了相互竞争，但省略前向效用更新、均值场极限和异质偏好。群体假设每月以同样资本重新分配，BIL 具有利率及流动性风险。 [论文原文](https://arxiv.org/abs/2311.04841)
- 模拟使用调整开盘价、分数单位与固定比例费用，对开盘集合竞价、临时停牌、价差变化、市场冲击、股息到账时差和税收作了简化。资金不计额外现金利息。Yahoo 可能事后修正价格或公司行动，缓存固定的是抓取当时的版本。

# 1034 隐含高斯漂移与期限利差配置

研究用途，已回测，待审阅。

## 论文与策略思路

**Portfolio Optimization in a Market with Hidden Gaussian Drift and Randomly Arriving Expert Opinions: Modeling and Theoretical Results**。Abdelali Gabih, Ralf Wunderlich，2023。arXiv 预印本采用非独占分发许可。阅读了 2023 年初稿、2024 年修订稿及 2025 年期刊版，期刊版采用 CC BY 4.0。 [arXiv 原文](https://arxiv.org/abs/2308.02049) · [arXiv 初稿全文](https://arxiv.org/pdf/2308.02049v1) · [期刊版](https://link.springer.com/article/10.1007/s10479-025-06796-1)

论文第 2 至 3 节以连续时间的 Ornstein–Uhlenbeck 过程描述不可观测的超额收益漂移。Kalman–Bucy 滤波器根据收益率更新条件均值和协方差。在齐次泊松过程的跳点，带高斯测量误差的专家意见再触发一次贝叶斯更新。第 4 至 6 节转化终值财富的幂效用问题，推导偏积分微分方程，并通过正则化讨论近优策略的存在和构造。原文为理论研究，没有实盘或历史样本、数据下载步骤、ETF 参数或回测口径。原文引言将数值实验指向 Kondakji（2019）的博士论文。

本实验保留单边递推、均值回归和条件方差三项机制。以 SPY 相对 BIL 的每日超额对数总收益为观测值，用日频单状态 Kalman 滤波估计漂移。模型把已滞后发布的 10 年减 2 年美债利差用于漂移的长期均值，以免把高度自相关的每日利差当成独立专家意见。期限利差每增加 1 个百分点，长期均值增加 4 个百分点的年化漂移。模型以 0 为中性均值，漂移半衰期取约一个交易季度，观测噪声用前一日及更早的 63 个交易日超额收益滚动估计，并设波动率下限。每周首个交易日收盘预测下一期漂移，沿用当日可用利差。预测均值高于 0.50 倍预测漂移标准差时目标为 SPY，其余时间配置 SHV。该阈值是配置规则，缺少统计显著性的含义。

## 开源同类实现

原论文的官方实现及复现包未找到。检索使用了完整标题加 `replication code`，`"2308.02049" Gabih Wunderlich github`，`Kondakji 2019 stochastic control portfolio source code`，以及在 GitHub、PyPI、QuantConnect、Quantopian 范围内检索 `hidden drift Kalman filter portfolio expert opinions`。最相关的两项为通用状态空间参考。

- statsmodels 的 Local Linear Trend 示例（BSD-3-Clause）把观测误差与状态扰动分开，并展示状态初始化。这里独立实现单状态均值回归模型，使用固定规则和单边结果，省略示例的全样本极大似然估计与平滑。 [示例源码](https://github.com/statsmodels/statsmodels/blob/main/examples/python/statespace_local_linear_trend.py) · [许可证](https://github.com/statsmodels/statsmodels/blob/main/LICENSE.txt)
- pykalman 的 `filter_update`（BSD-3-Clause）展示如何只用前一期后验和新观测完成递推。这里独立实现标量版本，观测方差随历史波动率变化，并由滞后的期限利差驱动状态转移。 [源码](https://github.com/pykalman/pykalman/blob/main/pykalman/standard.py) · [许可证](https://github.com/pykalman/pykalman/blob/main/LICENSE) · [PyPI](https://pypi.org/project/pykalman/)

两个项目仅作方法参考。本策略自行编写滤波和回测逻辑。

## 数据、执行与复现

- 行情由 yfinance 获取 Yahoo Finance 的 SPY、SHV、BIL 日线和分配事件。宏观输入是 FRED 的每日 T10Y2Y CSV。BIL 为超额收益基准，SPY 买入并持有为策略基准，采用相同的首次开盘成交成本。 [FRED 序列](https://fred.stlouisfed.org/series/T10Y2Y) · [FRED CSV](https://fred.stlouisfed.org/graph/fredgraph.csv?id=T10Y2Y)
- 从 2008-01-02 开始预热，回测区间为 2009-01-02 至 2025-12-31。样本内截止 2018-12-31，样本外使用随后交易日，延续已有滤波状态和组合仓位。模型参数由配置预先指定，原文无对应 ETF 参数。
- 每周首个交易日收盘形成信号，默认下一个交易日开盘换仓。先卖后买，按开盘价和扣除费用后的资金计算买入数量。每笔费用为 2 个基点，另计不利滑点 3 个基点。组合只在两只 ETF 之间切换，两条成交腿分别计数。年化换手率按每笔开盘中间价成交额除以成交前组合市值后求和，并按交易日数折算。
- 以 Yahoo 拆股调整口径的开盘和收盘价为基础，设置 `auto_adjust=False`。将股息和资本利得分配在除息日开盘按开盘价再投资，向前构造总收益单位。跨夜持有方先获得该分配的总收益，买入方只获得成交后的价格变动。开盘总收益单位只依赖前一收盘和当期开盘及除息事件，仓位按该开盘计算，收盘只用于估值和形成信号。
- 在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。首次运行将 yfinance 返回的原始表直接序列化为 CSV，并保存 FRED CSV 原始内容。缓存保存在 `data_cache/`，每个数据文件首行记录抓取时间，后续运行重用快照。输出包含样本内、样本外、全期和 SPY 基准指标，末行为 `RESULTS_JSON`。

## 稳健性与前视自查

- `PARAM_COMBOS_TRIED: 7` 包括 1 个正式配置和 6 个仅用样本内数据运行的替代设定。分别将状态半衰期改为 42、84 个交易日，将均值相对于预测标准差的门槛改为 0.35、0.65，移除宏观输入，或将单边费用和滑点各提高至 10 个基点。每次只改变所列设定。正式结果始终来自配置默认项。
- 信号按交易日向后移动至少一日。资金和成交量使用成交日开盘信息，收盘记录只影响当日估值及后续信号。
- 宏观观测最早在其日期之后第二个美股交易日收盘进入滤波器。假日或缺报时沿用此前可用值。FRED 日值存在美股收盘后更新，因此排除观测日期当日的宏观值。 [FRED 发布时间示例](https://fred.stlouisfed.org/series/T10Y2Y)
- 拆股调整后的相邻价比消除共同的未来拆股缩放，分配从除息日开盘起才生效。BIL 的历史反向拆股已反映在 Yahoo 价格和分配的共同单位中。程序检查拆股日是否出现疑似未调整的开盘跳变，遇到不一致时停止。
- 固定参数和单边滤波用于正式路径，稳健性输入截断于样本内边界。代码用相同参数比较全期路径的样本内信号与独立截断路径，检查未来行是否改变样本内信号。

## 已知缺陷与局限

- 无独立非作者审查
- SPY、SHV 和 BIL 为事后固定的持续存续 ETF，存在产品选择和存续偏差。样本外分割为回顾性划分，早期回测也早于论文发表时间，缺少真正的前瞻检验。
- 期限利差是宏观代理，省略原文的独立专家意见、泊松到达和跳跃更新。单风险资产日频滤波省略了连续时间和多资产协方差。离散全仓切换省略幂效用最优化、状态风险对冲项、偏积分微分方程和正则化，以及对专家信息价值和近优性的原文分析。 [原文](https://arxiv.org/abs/2308.02049)
- 使用当前 FRED 历史版本，无法确认逐日初始发布值。设定的发布滞后覆盖通常的发布时间，历史更正、较长延迟和数据供应商修订仍可能改变结果。FRED 于 2019 年 6 月切换利差计算的底层国债收益率来源。Yahoo 历史行情、除息日和分配额也可能修订。 [FRED 序列说明](https://fred.stlouisfed.org/series/T10Y2Y)
- 开盘模拟使用总收益等价单位和比例成本，允许零碎单位，假设卖出资金与除息日分配可立即使用，并忽略交收、税费、开盘竞价容量、价格冲击及对失真报价的手工修正。SHV 与 BIL 也有价格波动及久期、利率和跟踪误差风险。
- 日收益的高斯误差、线性利差关系和固定漂移速度可能随制度变化失效。两只 ETF 的集中暴露、开盘跳空、全仓切换及极端行情可能造成大幅回撤。稳健性只覆盖少量样本内变体。

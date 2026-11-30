# 1123 市场波动状态与动态配置

已回测，待审新策略。C583 的原论文为 Jinhui Li, Wenjia Xie, Luis Seco（2025），*Dynamic Investment Strategies Through Market Classification and Volatility: A Machine Learning Approach*。论文采用 arXiv 永久非独占发布许可。 [论文摘要](https://arxiv.org/abs/2504.02841) · [论文全文](https://arxiv.org/html/2504.02841v1)

## 思路与论文差异

对等权 ETF 篮子的每日含分派收益计算 22 个交易日的滚动标准差，用 K-means 划分 10 个波动状态。相邻交易日的状态转移次数加上对称 Dirichlet 先验，每种转移各加一个伪计数，用论文公式 (7) 的后验均值预测下一状态。每个状态从等权、最小方差、最大分散度及等风险贡献中选出历史复利收益最高的方法，再按预测状态的概率混合各方法的资产权重。状态评分不足 15 个观测时使用等权。四种方法及混合组合均为纯多头且无杠杆。

论文分别回测 2005 年 6 月至 2024 年 6 月的 11 只美国股票，以及 2015 年 1 月至 2024 年 6 月的五类资产。后者包括比特币，两组分别估计。本研究借鉴无需加密数据的配置框架，并按候选条目的方向使用跨资产 ETF。论文在整个样本上估计基础权重，本文在首次信号日和随后每月首个交易日收盘后，用截至当天的最近 1,260 个交易日重估聚类、转移概率、权重和状态评分。协方差向对角矩阵收缩 5%。状态收益评分用与当日收盘状态配对的当日开盘至下一交易日开盘的含分派收益。只计入估计时已结束的区间。基础配置和状态排名在同一历史窗估算。日度生成信号，目标权重改变才发起模拟调仓。 [论文第 2–3 节](https://arxiv.org/html/2504.02841v1#S2)

## 开源同类实现

用论文全名与 `2504.02841 GitHub code replication` 查找作者代码及复现包，并用 `KMeans volatility regime Markov allocation backtest`、`QuantConnect Quantopian regime detection`、`PyPI Riskfolio risk parity` 查找相关实现。未找到作者发布的专用回测代码。以下参考用于对照思路，代码均独立编写。

- Macro-Regime Tactical Asset Allocation（MIT）。对照了先截取历史滚动窗再预测，以及基于状态转移推进概率分布的实现。该项目以月频宏观数据和多期收益优化为主。本策略以日频价格波动划分状态，并按转移概率混合论文的四种配置。 [项目](https://github.com/tejaspandya9598/macro-regime-allocation) · [回测实现](https://raw.githubusercontent.com/tejaspandya9598/macro-regime-allocation/main/src/macro_regime/backtest/engine.py) · [状态转移实现](https://raw.githubusercontent.com/tejaspandya9598/macro-regime-allocation/main/src/macro_regime/regimes/transitions.py)
- Riskfolio-Lib（BSD-3-Clause）。阅读了风险平价教程对历史协方差估计和方差风险预算的处理。本策略用 SciPy 独立求解四种配置，并按时间顺序更新输入。 [PyPI](https://pypi.org/project/riskfolio-lib/) · [风险平价教程](https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/Tutorial%209%20-%20Risk%20Parity%20Portfolio%20Optimization.ipynb)

## 数据与执行

- Yahoo Finance 日频数据经 yfinance（Apache-2.0）下载。SPY、QQQ、EFA 覆盖美国大盘、美国成长和发达市场股票，IEF、TLT 覆盖不同久期的美国国债，GLD 提供黄金敞口。BIL 的含分派日收益仅用于超额 Sharpe。 [Yahoo Finance](https://finance.yahoo.com/) · [下载接口](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 下载期为 2008-01-02 至 2025-12-31。样本内为 2013-06-03 至 2018 年最后一个交易日，样本外为 2019-01-02 至 2025-12-31。前段数据用于滚动窗预热。样本外按相同月度规则更新模型，参数保持固定。对照基准在首日及每月首个交易日开盘等权配置同一 ETF 池，采用相同摩擦。
- 收盘信号至少滞后一交易日。成交量按成交日开盘价格、开盘前持有数量及可用现金确定。先卖后买，买单按可用资金等比例缩减。单边滑点 5 基点计入成交价，2 基点佣金按成交金额另计。现金不计息。换手率为双边成交金额除以相应日的调仓前开盘组合市值，再按每年 252 个交易日年化。交易数是成交的单标的买卖次数。
- `auto_adjust=False`。使用 Yahoo 拆股统一口径的开盘和收盘价，价格及每单位分派用各 ETF 首日开盘价归一化。收盘收益计入当日分派。模拟将除息日前一收盘持有的份额所对应的分派于除息日收盘计入现金。当日开盘资金预算不使用这笔分派。
- 收盘价与当日分派只在相应收盘或其后进入信号，BIL 不进入信号。状态评分的最后一个开盘到开盘区间在模型重估时已经结束。脚本比较截断到 IS 的默认信号及每日结果与完整运行的 IS 前缀。所有稳健性配置只读取 IS 数据。

## 运行与稳健性

在本目录执行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。脚本在 `data_cache/` 保存本次下载的未改动表和获取时间，复跑时复用快照。输出包含样本内、样本外、全样本及基准指标，末行是 `RESULTS_JSON`。

`PARAM_COMBOS_TRIED: 6`。默认规格外，分别单独调整波动窗口到 16 或 28 日、状态数到 8 或 12，并测试佣金与滑点同时翻倍。五项替代规格仅在样本内运行并输出指标，正式结果使用配置中的默认规格。

## 已知缺陷与局限

- 无独立非作者审查
- 资产池是回顾时指定的存续大型 ETF，忽略已退市基金和历史可选基金范围，仍存在存续和选择偏差。ETF 的历史指数和成分变更由基金价格反映。
- IS/OOS 日期为回顾性划分。月度重估只利用当时数据，但无法代替前瞻样本测试。风险模型和状态筛选共享训练窗，稀有状态的评分容易波动，尤其在危机状态和相邻状态反复切换时。
- 单一滚动波动率和一阶转移矩阵难以识别市场结构突变。EFA 的部分基础市场早于美股收盘。等权波动特征可能掩盖单一仓位风险，优化也可能集中于少数低波动资产。跨状态频繁切换会推高换手和摩擦成本。
- Yahoo 历史价格和分派可能被事后修订。缓存是一次下载的快照，缺少逐日历史版本。分派金额按除息日收盘入现金，可能早于真实支付日期。
- 开盘价同时用于确定成交量及成交价，用固定滑点和佣金近似执行。模型允许碎份额，未模拟排队、停牌成交、市场冲击、税费和交割约束。BIL 只是短债代理，价格中含基金费用及市场报价波动。
- 原论文股票和含比特币资产组、全样本权重估计、Gibbs 采样与混合时间诊断均未复现。仅采用可直接计算的后验均值，未传播转移参数不确定性。 [论文第 2–3 节](https://arxiv.org/html/2504.02841v1#S2)

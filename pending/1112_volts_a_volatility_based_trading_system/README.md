# 1112 VolTS 波动率、领先关系与趋势策略

研究状态为已回测，待审查。

## 论文来源

**VolTS: A Volatility-based Trading System to forecast Stock Markets Trend using Statistics and Machine Learning**，Ivan Letteri，2023 年。采用 2023-08-17 发布的 arXiv v2，论文许可为 CC BY 4.0。[论文](https://arxiv.org/abs/2307.13422)

原文用 MetaTrader5 经 TickMill 获取美股日线 OHLC，计算 Parkinson、Garman–Klass、Rogers–Satchell、Yang–Zhang 四种历史波动率。其研究用 2020 年 5 月至 2023 年 5 月的数据做分析，在中波动率组重点考察 2022 年 11 月至 2023 年 5 月的窗口，搜索 2 至 30 个交易日的 Granger 滞后，最终取 5 日。再用领先股价格趋势指导目标股的方向。文中回测为 2023 年 4 月 8 日至 6 月 1 日，报告的回测窗口和关系识别窗口相交。[方法、结果与附录](https://arxiv.org/html/2307.13422)

## 策略规则

1. 用最近 21 个交易日的 OHLC 计算四个年化波动率估计并取等权平均。每月首个有行情的周五收盘，用截至当日的 252 个有效波动率观测的均值做横截面 K-means++ 三组聚类，按中心波动率选中间组。
2. 在中间组内对每个有序股票对检验波动率序列。使用论文选出的 5 日滞后和附录的单次检验阈值 0.025。每只目标股最多选一个领先股，即通过阈值且 p 值最小的候选。若没有候选，该目标保持空仓。
3. 每个有行情的周五收盘，若领先股收盘价高于或等于其 21 日均线，则给目标股分配多头权重。活跃目标等权，单股上限 25%，剩余资金留作现金。周五休市时跳过该周信号。每月重新估计股票对，周内沿用最近一次估计。

保留论文中的波动率估计、三组聚类、Granger 筛选和领先股趋势传导。用标量均值的欧氏距离代替 DTW，以滚动估计代替事后选窗口，采用周频多头和现金切换。研究直接使用表 1 的九只股票，执行部分采用同一组合的风险上限和成本假设。

## 开源同类实现

- Frankline Misango 的 VolTS 目录及其中的聚类、因果检验、信号和回测模块，MIT。该实现展示了对每只股票的平均波动率做标量聚类，以及如何在 `statsmodels` 中指定检验方向。其简化信号同时要求领先股波动率和目标股价格上行，回测器按信号当日的目标股收盘价成交。这里独立编写代码，按论文示例以领先股价格均线生成方向，从滚动窗口重新选对，成交和定量均使用后续开盘。[仓库](https://github.com/FranklineMisango/Algorithmic_Trading_and_HFT_Research)
- scikit-learn 的 `KMeans` 和 statsmodels 的 `grangercausalitytests` 均为 BSD-3-Clause。阅读接口后直接调用已安装的库，固定 K-means++ 初始化方式及随机种子，Granger 输入第一列是目标、第二列是领先候选，且只计算指定阶数。[KMeans](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.KMeans.html) · [Granger 检验](https://www.statsmodels.org/stable/generated/statsmodels.tsa.stattools.grangercausalitytests.html)
- 使用 `"2307.13422" Letteri GitHub replication`、`"Ivan Letteri" "AITA" GitHub`、`"VolTS" "Letteri" site:pypi.org OR site:quantconnect.com OR site:quantopian.com OR site:kaggle.com` 查找作者代码、教程、复现包、平台笔记本及 Python 包。除上述第三方实现外，未找到原作者发布的源码或独立的完整复现包。

## 数据、区间与执行

- 数据仅取自 Yahoo Finance 的公开日线，经 yfinance 下载。股票池为 MSFT、GOOGL、MU、NVDA、AMZN、META、QCOM、IBM、INTC。SPY 用作买入持有基准，BIL 的日收益用作超额 Sharpe 的现金代理。yfinance 库许可为 Apache-2.0，行情受数据提供方条款约束。[yfinance 下载接口](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 下载从 2022-07-01 开始，早期行情仅用于预热。IS 为 2023-09-01 至 2024-12-31，OOS 为 2025 年首个交易日至 2026-11-25。OOS 沿用 IS 的期末现金和头寸，按相同规则顺序更新模型。全样本期内 SPY 以回测首日开盘买入并持有，采用同样的单边成本。
- `auto_adjust=True` 以 Yahoo Finance 提供的拆股及股息总回报口径调整 OHLC，再以各标的首个预热收盘价为单位归一化。程序把 yfinance 返回的完整表原样序列化为 CSV，首行记录 UTC 抓取时间，存放在 `data_cache/`。同一配置再次运行读取已保存的快照。
- 信号使用交易所当地时间的周五收盘及之前的数据。买卖发生在下一交易日开盘。用开盘价估算当时组合价值和成交数量，先卖后买，买入按剩余现金同比例缩减。成交滑点为每边 7 个基点，佣金为每边 3 个基点，佣金按含滑点的成交金额计算。以调整后的收盘价计量当日价值，现金收益为零，期末按市值计量。
- CAGR、波动率、Sharpe 和总成交额换手率按每年 252 个交易日年化。换手分子为买卖金额之和，以当日成交前开盘组合价值为分母。`n_trades` 按实际成交的标的方向逐笔计数。超额 Sharpe 以策略日收益减 BIL 日收益后计算。

## 运行和稳健性检查

在策略目录内运行：

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

`PARAM_COMBOS_TRIED: 6`，包括默认配置和五个仅用 IS 行情运行的单项变动。波动率窗口改为 16 或 26 日，Granger 滞后改为 4 或 6 日，另将佣金和滑点同时翻倍。默认配置用于正式结果，OOS 数据只运行默认配置。程序独立运行默认配置的 IS 部分，核对其信号与逐日结果是否与正式运行的 IS 部分一致。

前视检查覆盖四项。其一，收盘信号最早在下一交易日开盘成交，数量在该次开盘确定。其二，波动率与均线只需收盘后已知的日线字段，BIL 仅在事后计算指标时使用。其三，拆股和股息导致的未来统一比例回溯调整，在标的内部归一化、价格比率和开盘定量中抵消。分别给各标的的 IS 历史价格乘以不同常数后，重算的信号和逐日结果一致。其四，备选参数的输入在 IS 末截断，OOS 的滚动更新只使用当时已经收盘的观测。

## 已知缺陷与局限

- 无独立非作者审查
- 股票池为论文事先列出的固定九股，在本回测起点之前已经公开，但原作者如何选取这些大型股票仍可能涉及幸存者偏差和选择偏差。组合偏向美国大型科技股，覆盖面有限。
- OOS 切分为回顾性设定，采用按时间顺序更新的滚动模型。尚未建立实时前瞻记录或在独立股票池、市场上重复研究。
- Granger 检验使用重叠窗口估计的波动率水平，存在强自相关、非平稳和共同因子风险。每月同时检验多个股票对，p 值未经多重检验校正。对目标波动率的条件预测关系只用于筛选，领先股价格趋势能否预测目标收益仍是独立假设。允许双向关系，未检验结构因果或协整。
- 与原文相比，未复现 AITA 的 KNN 异常处理、DTW、滞后搜索、图结构选择和原样本成交。原文在正文、附录和结果图中对输入和样本股票的描述有出入，例如表 1 不含 TSLA，但中波动率组讨论中出现 TSLA。这里以表 1、正文的波动率输入和附录阈值为准。[原文](https://arxiv.org/html/2307.13422)
- 行情以当前 Yahoo Finance 快照为准。历史错误更正、公司行动调整和数据缺漏都可能改变结果，快照无法恢复每个历史时点的数据发布版本。
- 日线开盘价假设可以按相同标准成交，成交量、开盘竞价冲击、部分成交、整股限制、税费和实际分红到账时间均未纳入。模型用总回报等效价格和可分割单位近似分红再投资。组合现金不计息，SPY 基准保持全仓，二者的风险暴露不同。BIL 的基金费用和价格波动影响超额收益口径。

# 1132 · OFTER 行业 ETF 轮动

研究状态为已回测，待审查（新）。

## 论文与策略

**OFTER: An Online Pipeline for Time Series Forecasting**，Nikolas Michael, Mihai Cucuringu, Sam Howison，2023，CC BY 4.0。[arXiv:2304.03877](https://arxiv.org/abs/2304.03877)

原文第 3 节用时间序列嵌入、PCA 和按目标加权的距离查找相似历史状态，再用这些状态估计下一期目标。原版通过秩一更新维护 PCA，并按已经兑现的预测损失在 kNN、广义回归神经网络（GRNN）和 OLS 之间选择。第 4.3 节的金融面板包含 10 只 ETF 和 200 只金融股。表 1 给出金融面板有 5,022 个时点，收益评估图展示约 2014–2020 年的区间。原文按个别 ETF 相对 SPY 的次日收益评估预测，在假设的日频多空组合中计算损益，忽略交易成本与流动性约束。[论文全文](https://arxiv.org/pdf/2304.03877)

本策略采用接近 OFTER-DR 的滚动 PCA 与相关性加权 kNN。原文的十只 ETF 全部用于建立市场状态，SPY 同时充当超额收益基准，其余九只行业 ETF 参加排名。用各 ETF 过去 1、2、3 个交易日的总回报、绝对回报、对数成交量之差，以及 VIX 同期变动作为特征。每个信号用最近 800 个标签已兑现的交易日重新估计标准化和 PCA（保留 90% 的方差）。按目标 ETF 分别用绝对值至少为 0.01 的皮尔逊相关系数平方给主成分距离加权。各 ETF 的 20 个最近邻的历史超额收益均值为预测分数。

预测目标是从拟成交开盘起算 5 个交易日的开盘到开盘总回报减去同期 SPY 总回报。每周按预测分数取前 20%，向上取整为两只 ETF，等权做多。该口径沿用论文的条件预测与截面筛选，把日频方向交易改为周频行业轮动。用窗口内重算替代秩一更新，保留固定 kNN 模型，省去最大相关变换、原始特征补回、ARIMA 预滤波和在线模型切换。特征范围只包括可从 Yahoo Finance 直接获取的 ETF 与 VIX 日数据。

## 开源同类实现

作者复现代码 **none found**。检索覆盖 GitHub、论文全文及配套材料、PyPI、QuantConnect、Quantopian 和公开教程。使用的检索词包括 `"OFTER" "Nikolas Michael" github Python software code`、`"2304.03877" site:github.com OFTER code`、`OFTER temporal embedding regression forecasting replication PyPI QuantConnect Quantopian GitHub kNN PCA sktime` 和 `site:pypi.org "OFTER" "forecasting" "Nikolas Michael"`。

- sktime 把时序预测转为表格回归的滑窗实现和 kNN 教程（BSD-3-Clause）示范了如何配对历史窗口和未来目标。本策略每周构造一次多资产状态，采用直接预测、目标专属的 PCA 空间距离及可成交时点的标签，教程使用单序列递归预测。参考窗口对齐思路和回归接口，代码自行实现。[滑窗源码](https://github.com/sktime/sktime/blob/main/sktime/forecasting/compose/_reduce.py) · [kNN 教程](https://www.sktime.org/en/latest/examples/01_forecasting.html)
- scikit-learn 的滞后特征示例（BSD-3-Clause）演示了带间隔的时间顺序切分。本策略沿用先确定每个标签可用时间的思路，用开盘标签结束日决定窗口边界，模型按周滚动拟合。示例的模型和交叉验证流程未移植，PCA 使用 scikit-learn 的公开接口。[示例源码](https://github.com/scikit-learn/scikit-learn/blob/main/examples/applications/plot_time_series_lagged_features.py)

## 数据与运行

- 使用 yfinance 免费下载 Yahoo Finance 的 ETF 日线和公司行动数据，以及 `^VIX` 日线。SPY 买入持有为基准，BIL 总回报作为计算超额夏普的无风险代理。BIL 的数据仅用于评价。yfinance 库使用 Apache-2.0 许可。[Yahoo Finance](https://finance.yahoo.com/) · [yfinance](https://github.com/ranaroussi/yfinance)
- 下载期为 2007-08-01 至 2025-12-31。业绩区间为 2012-01-03 至 2025-12-31。样本内截至 2019-12-31，样本外为 2020-01-02 至 2025-12-31。切分时延续已有仓位。样本外允许在标签兑现后更新训练窗口。
- 使用 Yahoo 的拆分复权开盘和收盘。用除息日分配金额和上一交易日收盘构造向前累乘的总回报因子，同日开盘与收盘使用同一因子。除息再投资在复权单位的价格中近似实现。[Yahoo 复权口径](https://stage.help.yahoo.com/kb/adjusted-close-sln28256.html)
- 配置在 `config.yaml`。首次运行把 yfinance 返回的完整表直接序列化为 CSV，第一行记录 UTC 下载时间，文件保存在 `data_cache/`。后续运行读取同一数据快照。缓存中的 CSV 是 yfinance 返回表的保存格式，Yahoo 日线接口的传输格式是 JSON。
- 手续费单边 2 bps，滑点单边 3 bps，按实际开盘成交名义金额扣除。成交量由开盘价格、旧仓位、可用现金和目标权重求解，保留成本所需的现金。使用收盘价计算每日组合收益与回撤。SPY 在样本首日开盘买入并承担同样的成本，策略和基准均在期末收盘计价。换手按买入与卖出名义金额之和除以开盘调仓前组合价值，并按每年 252 个交易日年化。每个 ETF 的单次净调仓计一笔成交。

在策略目录内运行以下命令。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 前视自查

- **信号与成交**。每周首个交易日的完整日线可用后计算信号，默认下一交易日开盘成交。训练标签最迟在信号日开盘兑现。替换一个实际调仓日及其后的收盘行情，确认当日及更早的目标权重、复权开盘、成交数量和调仓后的现金一致，现金均非负。
- **数据可用时点**。ETF OHLCV 和 VIX 的特征在当日日线发布后使用。VIX 常规发布时段可能长于 ETF 常规交易时段，因此这里的信号时点指盘后日线已发布时。无宏观或财报特征需要估计公告滞后，BIL 只用于计算收益统计。[Cboe VIX 方法说明](https://cdn.cboe.com/resources/indices/governance/Volatility_Index_Methodology_Cboe_Volatility_Index.pdf)
- **拆分与分配**。特征使用价格比率和对数成交量变化，避免直接输入未来拆分会改写尺度的历史绝对价格。成交使用拆分复权单位和仅由上一交易日收盘、当日除息分配决定的增量调整。检查了快照中的行业 ETF 拆分日，并用 Yahoo 的复权收盘对照计算出的日收益。
- **样本切分**。默认规格先写入配置。训练集对每个信号按标签结束日截断，标准化、PCA 和相关系数均只在该滚动训练集内计算。只用截止样本内末日的快照重跑默认策略，其样本内每日收益、换手和成交笔数与完整运行的同期输出一致。

## 稳健性检查

`PARAM_COMBOS_TRIED: 6` 为不同设置的数量，含一组默认和五组样本内备选。逐项改变邻居数至 15 或 30，滚动窗口至 600 或 1,000 个交易日，另测双倍手续费和滑点。备选设置的训练、成交与评价全部限制在样本内，正式输出使用预设的默认规格。

## 已知缺陷与局限

- 无独立非作者审查
- 固定 ETF 池来自 2023 年论文。它用于更早时期属于事后选池，样本仅涵盖长期存续的行业基金。没有重建当时可选或后来清盘的基金范围，也没有纳入后续增设的行业 ETF。基金内部行业定义和成分随时间变化。
- 样本外边界是回顾性划分，且部分样本外日期早于预印本发表。滚动测试反映历史模拟，时段和资产范围有限，也未做多重检验校正或其他市场的独立复现。
- Yahoo 快照会因供应商纠错、分配额或拆分记录回补而改变，缺少逐日存档及实际送达时间。历史复权单位假定供应商完整处理拆分，拆分附近的成交量口径仍可能变动。日线发布延迟无法从快照追踪。
- 同一开盘价可同时用于定量和成交，属于理想化假设。分数份额、开盘买卖同步、简化的现金结算及除息再投资均可能低估实际摩擦。固定比例成本无法模拟竞价深度、开盘跳价后的执行延迟、停牌、市场冲击、税负及分配到账时差。
- 每周仅配置两只行业 ETF，存在显著行业集中、总体股市暴露和风格漂移风险。五日训练标签互相重叠，节假日会令实际调仓间隔偏离预测期。高维近邻容易受市场状态变化和成交量异常影响。SPY 基准衡量相对宽基表现，BIL 含有基金特有的费用和价格波动。
- 复现范围限定为 OFTER 的滚动嵌入和近邻预测思想。未重建原文的金融个股、Fama–French 因子和 49 个行业组合，也未复现秩一 PCA 更新、最大相关变换、原特征补回、GRNN、ARIMA、OLS 模型切换、原文的日频多空组合及辅助预测任务。[原论文](https://arxiv.org/abs/2304.03877)

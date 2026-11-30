# 1114_forecasting_the_performance_of_us_stock

研究状态为已回测，审查状态为待审查。

## 策略思路

分别预测 SPY 和 IWM 自下一次可执行开盘起的五个交易日总收益。两只 ETF 各用一个随机森林模型，共用特征，各自拟合自身的收益标签。输入为两只 ETF 各自的 1、2、5、20 日收盘总收益、当日日内收益、20 日波动率、各窗口的大小盘收益差和 20 日收益相关性。模型在每个自然季度第一次发出信号时，以已经到期的历史日度标签在扩展窗口上重训。周五收盘预测为正的 ETF 获得 50% 目标权重，剩余部分保留为现金。基准为样本首日开盘各买入半数资金的 SPY 与 IWM，随后持续持有。

## 论文与改编

**Forecasting the Performance of US Stock Market Indices During COVID-19: RF vs LSTM**，Reza Nematirad, Amin Ahmadisharaf, Ali Lashgari，2023。论文采用 arXiv 非独占分发许可。[arXiv 条目](https://arxiv.org/abs/2306.03620) · [原文 PDF](https://arxiv.org/pdf/2306.03620) · [论文许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

论文使用 2009-06-01 至 2023-03-31 的标普 500 和罗素 2000 指数历史，未注明供应商。图 2 的三个实验从同一历史起点开始，训练与测试分界依次约为 2020、2021、2022 年 1 月。第 2 节和第 5 节描述缺失值与日期清理、均值归一化和按时间滚动交叉验证，随机森林用随机搜索，LSTM 用贝叶斯优化。第 5 节表 1 的随机森林输入窗口为一至两期，具体参数随指数与训练区间变化。论文用 MSE 和 R² 比较预测，图 3 至图 6 展示指数水平。论文未交代可用于核对的完整标签对齐、归一化拟合边界与数据版本，也未给出成交和成本规则。[原文第 2、5、6 节](https://arxiv.org/pdf/2306.03620)

本策略沿用两个规模指数、随机森林回归、时间顺序训练和疫情前后对照，以 ETF 的开盘至开盘收益作为交易标签。以疫情前为样本内评价区间，样本外采用同一套模型参数按季度更新。固定的浅树及叶节点样本数是在查看样本外结果前指定的研究设定。树模型直接使用比例与波动率特征，省去均值归一化。LSTM、原文调参过程、D2/D3 实验和指数水平误差对照留在论文范围内。本地回测独立定义持仓、成交与基准。[原文 PDF](https://arxiv.org/pdf/2306.03620)

## 开源同类实现

对论文标题、作者及 `2306.03620 code replication GitHub` 的检索结果为 `none found`，未找到作者代码或直接复现包。另检索了 `random forest S&P 500 yfinance walk forward notebook`、`scikit-learn lagged features time series split gap`、`QuantConnect random forest regression research` 和 `PyPI sklearn time series skforecast`。以下仅参考方法，策略代码为独立实现。

- `market-direction`（MIT）的滚动回测及截断历史检查提供了时序评估参考。本实现采用按标签真正到期日隔离样本以及用截断历史复算特征的思路，两只指数 ETF 用季度扩展窗口预测收益幅度，并用滞后开盘成交及模拟成交金额计费。参考项目采用个股分类和概率校准。[项目](https://github.com/madeiragab/market-direction) · [滚动回测](https://github.com/madeiragab/market-direction/blob/main/src/marketdir/backtest.py) · [时序检查](https://github.com/madeiragab/market-direction/blob/main/scripts/check_leakage.py)
- scikit-learn 滞后特征示例（BSD-3-Clause）展示了随机切分和带时间间隔的顺序切分如何影响树模型评价。本实现按开盘标签到期日切分，并把同一份固定配置送入开盘成交模拟。[官方示例](https://scikit-learn.org/stable/auto_examples/applications/plot_time_series_lagged_features.html)
- `Stock Movement Prediction Algorithm`（仓库未列明许可）展示了 SPY 五日方向的滚动训练和现金切换。本实现使用两只 ETF 的五日收益回归、零阈值及开盘成交，不采用该项目的分类置信度或 52 周区间特征。[项目](https://github.com/hb494/stock-movement-prediction)
- QuantConnect 的随机森林回归教程（示例许可未注明）提供了一个单步价格水平预测对照。本实现独立构造收益特征与标签，数据与回测均在本地流程中处理。[只读教程](https://www.quantconnect.com/docs/v2/research-environment/applying-research/random-forest-regression)
- PyPI 的 `skforecast`（软件 BSD-3-Clause，文档 CC BY-NC-SA 4.0）提供多步回归的通用框架。本实现用现有的 scikit-learn 和显式到期约束，无需新增依赖。[PyPI 项目](https://pypi.org/project/skforecast/)

## 数据、时间与成交假设

- 日线及分配事件来自 Yahoo Finance，由 yfinance 的 `PriceHistory` 解析公开日线接口。SPY 和 IWM 用于训练、信号、模拟及基准，BIL 仅用于超额夏普率。`data_cache/` 保存 yfinance 原始下载表的完整 CSV 序列化，首行是各表下载的 UTC 时间。本地再次运行直接使用这些快照，输出 `DATA_FETCHED_AT` 为各表下载时间中的最新值。[yfinance 项目与 Apache-2.0 许可](https://github.com/ranaroussi/yfinance) · [历史接口](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html)
- 样本覆盖 2009-06-01 至 2023-03-31，2012-01-03 起统计回测。2012-01-03 至 2019-12-31 为 IS，2020-01-02 至 2023-03-31 为 OOS。OOS 从 IS 结束时的持仓和现金继续，模型可使用当时已经观测到的 OOS 到期标签更新。所有稳健性对照只使用 IS 及更早的数据。
- 交易日周五收盘后，等两只 ETF 的当日开收盘与已生效分配数据可用再生成信号。当周周五休市则跳过该周信号，常规成交在下一交易日开盘。训练标签从信号日后第一个可执行开盘算起，至五个交易日后的开盘结束，只有终点开盘已发生才纳入训练。BIL 的当日收盘收益在事后计算指标，回测没有宏观发布日期或财报输入。
- 按成交日开盘估值、定量并模拟成交，先卖后买。配置中的单边佣金为 2 bps、滑点为 3 bps，均按成交金额计入。买入预算含费用，资金不足时按比例缩减买入。现金不计息，期末按收盘估值。`turnover` 是买卖总金额占成交前开盘资产价值之比的年化累计值，`n_trades` 逐 ETF 计数。
- 使用 `auto_adjust=False` 返回的 Yahoo 拆股口径开收盘价，弃用 `Adj Close`。用可见的除息日现金分配向前递推总收益开收盘序列，将分红和资本利得分配视为在除息日开盘再投资。隔夜回报计入原有持仓，除息日开盘新买入只参与成交后的回报。回测以总收益等效单位处理碎股和开盘估值，不用成交日收盘价计算数量。[Yahoo 复权说明，未注明开放许可](https://help.yahoo.com/kb/SLN28256.html)

## 运行与稳健性

在本目录运行：

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

实际运行了四组参数方案。正式配置为每叶至少 20 个训练样本，另在样本内评估 12 和 28，以及默认模型信号下佣金与滑点同时翻倍的情形。默认方案在截断的样本内重复运行以核对结果一致性，属于同一组参数。`RESULTS_JSON` 始终对应默认配置。

前视自检覆盖信号、数据可用时间、拆股和样本切分。程序核对开盘成交晚于信号日收盘，训练标签终点不晚于训练日开盘。程序截掉样本外行情并将样本内原始价格及现金分配统一缩放，检查总收益价格和特征保持一致，以模拟后续拆股统一重定基。再用截断后的历史重训并模拟样本内交易，对照全程回测的样本内逐日结果。

## 已知缺陷与局限

- 无独立非作者审查
- 两只 ETF 的选择基于论文关注的指数，但在回顾时固定为持续存续的基金，存在代理产品选择与存续偏差。策略没有逐个选择指数成分股，无法评价因成分股变更或指数编制引起的影响。
- 样本切分在疫情事件发生后设计。顺序样本外覆盖同一场历史冲击，无法区分疫情效果、市场长期制度变化和同期宏观冲击，也无法证明对未来事件的外推能力。训练使用重叠的五日标签，模型误差相关，有效独立样本少于观察数。
- 开盘价成交、固定金额比例滑点、同时开盘卖买及可分割份额均属模拟假设。没有模拟实际拍卖成交量、容量、结算、税费或冲击。现金收益设为零，BIL 只是事后超额收益的可投资代理，包含基金跟踪与流动性噪声。
- 现金分配于除息日开盘再投入，早于实际到账，假设可即时再投资。Yahoo 快照是事后抓取，历史价格、分配和拆股记录可能被修订，行情无逐日版本，截断检查不能检出供应商历史更正或整市缺失日。yfinance 的日线解析接口若变更，重新抓取可能需要维护。
- 原文的 LSTM、指数水平拟合、均值归一化、随机搜索、贝叶斯优化和 D2/D3 实验均未复刻。ETF 价格、费用、跟踪与分配使本策略的收益定义有别于论文的指数水平。RF 用固定浅树学习非线性关系，输入较窄，无法直接纳入突发消息、宏观信息或个股特征，可能面临过拟合、风格失效与换手成本。[原文 PDF](https://arxiv.org/pdf/2306.03620)

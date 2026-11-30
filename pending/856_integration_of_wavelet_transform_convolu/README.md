# 856_ integration_of_wavelet_transform_convolu

研究状态为已回测，审查状态为待审查。

## 论文来源与策略思路

Junjie Guo（2025），*Integration of Wavelet Transform Convolution and Channel Attention with LSTM for Stock Price Prediction based Portfolio Allocation*，arXiv v2，[论文](https://arxiv.org/abs/2507.01973)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。

论文使用 AAPL、AMZN、GE、MSFT 在 2013-10-01 至 2023-09-29 的日频 OHLCV，按 80% / 20% 划分训练与测试。第 4 节先将输入分解为小波近似和细节系数，在系数域卷积并重构，再用基于离散余弦变换的通道注意力重标定特征，由 LSTM 预测价格。训练使用 Adam 和均方误差。第 5 节根据预测方向建立日频多空信号，构建等权组合并与买入持有及五类预测模型比较。

本研究保留原股票池、价格序列的多尺度处理、预测方向和等权配置，采用候选 C520 的 Savitzky–Golay 滤波与 Ridge 回归，并加入独立实现的 Haar 小波细节。每个信号日仅使用截至当日收盘的 60 个交易日。二阶 Savitzky–Golay 多项式在 15 日窗口右端取值，构造 5、21、40 日平滑动量。Haar 特征使用 4、8、16、32 日尺度，提取最近完整块的细节及该尺度的细节均方根。同一模型还使用 5、21、40 日的平均对数日内收益和高低价对数区间。各股合并训练标准化后的 Ridge，预测从下个开盘起 21 个交易日的开盘到开盘对数总收益。每月首个开盘对预测值为正的股票等权配置，其余权重为零，全部非正时持有现金。

## 「开源同类实现」

作者代码或复现包：none found。查找词包括 `"2507.01973" GitHub replication code Junjie Guo wavelet channel attention LSTM`、论文全名、`WTConv1d wavelet stock price prediction GitHub`、`stock wavelet LSTM trading notebook QuantConnect Quantopian` 与 `PyWavelets Savitzky Golay PyPI`。下列参考仅用于设计与查阅 API，源码、数据、权重和发布结果均未引入。

- BGU-CS-VIL 的 WTConv1d（MIT）。阅读了通道独立的近似/细节分解、分尺度卷积与逆变换实现。策略用回看窗口中的固定 Haar 细节代替可学习卷积和逆变换，并明确限定特征的最晚观察日。[WTConv1d 源码](https://github.com/BGU-CS-VIL/WTConv/blob/main/wtconv/wtconv1d.py)
- cxmko 的 S&P 500 预测项目（未发现公开许可证）。阅读了对完整序列做周期边界小波去噪、在切分前拟合缩放器、再构造 CNN/LSTM 输入的预处理。这里逐日从历史窗口提取特征，且缩放器在每次拟合时只接收标签已到期的训练样本。[项目](https://github.com/cxmko/SP500-Price-Prediction) · [预处理源码](https://github.com/cxmko/SP500-Price-Prediction/blob/main/scripts/preprocess.py)
- QuantConnect 的 SVM Wavelet Forecasting 教程（论坛页未注明许可证）。阅读了分解最近窗口并将预测方向用于配置的思路。该教程使用外汇与 SVM，本文使用四只美国股票与单个 Ridge 模型。[论坛教程](https://www.quantconnect.com/forum/discussion/9540/strategy-library-addition-svm-wavelet-forecasting/)
- PyWavelets（项目说明为 MIT，发行元数据另列 BSD-3-Clause）。查阅了多层一维离散小波的近似与细节分解。这里直接计算固定相邻半块的均值差，不依赖 PyWavelets 或外部填充模式。[PyPI](https://pypi.org/project/PyWavelets/)
- SciPy（BSD-3-Clause）。通过已安装的 SciPy 调用 `savgol_coeffs`，用 `pos=window_length-1` 评估尾端，得到只需过去观测的滤波系数。[PyPI](https://pypi.org/project/scipy/) · [API 文档](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.savgol_coeffs.html)

## 数据、样本与执行

- 数据全部取自 Yahoo Finance，经 `yfinance` 下载美国股票及 BIL 的日线和公司行动。`data_cache/` 中每只股票或 ETF 的文件保存 `yfinance` 返回表未经策略调整的 CSV 序列化，首行记 UTC 抓取时刻。Yahoo 的上游行情响应是 JSON。现有快照直接重用，`DATA_FETCHED_AT` 取使用文件中最晚的抓取时刻。[Yahoo Finance](https://finance.yahoo.com/)
- 数据起始日 2010-04-01。热身期延续到 2013-09-30，样本内 2013-10-01 至 2021-09-30，样本外 2021-10-01 至 2023-09-29。回测跨过切分点连续计值。基准以首日开盘等权买入同四只股票后持有，权重随价格变化。BIL 的日收益只用于计算超额 Sharpe，策略的空闲现金收益为零。
- 样本内逐月用 756 个历史信号日的成熟标签拟合模型和标准化器。样本外模型在样本内末日收盘冻结。预测特征仍按每个信号日更新。配置中的默认超参数由实现时预先固定，采用 25 的 Ridge 正则化系数和零预测阈值。
- 信号使用至月初成交日之前第一个交易日的收盘数据，默认滞后 1 个交易日。用成交日开盘价格基准和对应开盘资产价值确定模拟数量。每笔买卖分别按名义金额扣除 5 bps 费用和 5 bps 滑点，合计单边 10 bps。扣费后配置目标权重，买入金额由开盘可用资金约束。每个发生变动的股票计一笔成交，换手率为买卖双边名义额占成交前组合价值的比率按 252 日年化。
- 使用 Yahoo 已拆股调整的 OHLC。公司行动分派按 Yahoo 给出的同一计价单位处理。组合用前向连乘的总收益单位，持仓在除息日开盘按开盘价再投资分派。当日开盘的买入者不计入当次分派。仓位在收盘估值，成交日收盘价不进入该日开盘估值或数量计算。

在策略目录运行：

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视自查

`PARAM_COMBOS_TRIED: 6`。默认规格执行全程。其余五组限制在样本内，分别将平滑窗口改为 11 或 19 日、Ridge 系数改为 12.5 或 50，以及同时将费用和滑点翻倍至各 10 bps。每次仅更改对应设定，官方 JSON 使用默认配置。

- 信号滞后：所有窗口以信号日收盘为右端，次日开盘才允许成交。改动首个成交日的收盘字段后，首笔信号和开盘估值相同。
- 数据可用时点：OHLC 特征在日线收盘后使用，开盘估值取当日开盘价和当日已生效分派。没有财报或宏观序列参与信号。每个训练标签的退出开盘不得晚于该次拟合截至日，BIL 不参与预测和成交。
- 拆股和复权：使用价格比例及分派的前向递推，模拟股数从开盘计价确定。将切分前的价格和分派统一按同一比例缩放，复核训练前缀的特征与开盘估值相同，并检查原数据中 Yahoo 记录的拆股日开盘价格连续性。
- 样本隔离：截断输入至样本内末日后，默认策略的样本内目标权重和每日结果与全程运行一致。复核首个样本外成交后标准化器和 Ridge 均未继续拟合。所有敏感性试验止于样本内末日。

## 已知缺陷与局限

- 无独立非作者审查
- 固定使用论文事后列出的四只大型股，存在幸存者偏差、股票选择偏差与集中度风险，无法推及当时完整的标普 500 成分股。
- IS/OOS 切分为回溯研究设计，测试期在论文公开之前且只有约两年。冻结参数无法消除市场状态变动或研究设计层面的事后选择。相邻日的 21 日训练标签重叠，同期股票收益也相关，有效独立样本数低于训练行数。
- 原文未交代行情供应商、详细训练超参数、调整方式、交易成本、信号成交时刻和股票卖空实现。本研究未复现小波系数域可学习卷积、逆小波重构、DCT 通道注意力、LSTM、成交量输入、价格水平预测、日频多空、其他五种神经网络对照或论文的预测误差比较。
- Yahoo 提供当前历史快照，原始行情、分派与公司行动可能追溯修订。GE 有分拆、并股及之后的历史回调，使用 Yahoo 的调整口径意味着将有关处理折算进母公司价格序列，未逐项模拟分拆后证券的持有与处置。除息日开盘自动再投资采用总收益近似，分派实际到账与可再投资日期可有差异。
- 模拟允许分数单位，并假设开盘可以按给定费用和滑点完成成交，未模拟竞价数量、市场冲击、成交概率、税费和结算约束。BIL 是含基金费用、价格波动和市场摩擦的现金近似基准。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

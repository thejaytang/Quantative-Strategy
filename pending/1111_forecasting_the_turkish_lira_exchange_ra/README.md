# 1111_ forecasting_the_turkish_lira_exchange_ra

研究状态为已回测，待 Gatekeeper 审查。策略检验美元兑土耳其里拉的变动能否为美国上市的美元指数基金 UUP 提供方向信号。

## 论文与策略

Mostafa R. Sarkandiz，2023 年。*Forecasting the Turkish Lira Exchange Rates through Univariate Techniques: Can the Simple Models Outperform the Sophisticated Ones?* [arXiv:2302.08897](https://arxiv.org/abs/2302.08897)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。

论文考察 2022 年 5 月至 12 月间的 USD/TRY 日度报价。正文给出 85%／15% 的训练测试比例，表 10 列出 179 个建模观测，表 11 列出 33 个样本外观测。作者考察了单位根、平稳性、结构变化及 ARIMA 残差的 ARCH 效应，并比较 Brown 简单指数平滑、Holt 平滑、自回归类模型和朴素预测。Brown 平滑在 RMSE 和 MAE 上居首，朴素预测在 SMAPE 上居首。作者报告非正态残差及有限的模型解释力，并把长记忆与状态切换的区分留作进一步研究。原报价来自 [ExchangeRates.org.uk](https://www.exchangerates.org.uk/USD-TRY-exchange-rate-history.html) 的公开页面，论文未注明数据再分发许可。

实现保留论文第 3 节公式 (4) 及表 10 的 α = 0.026。对 USD/TRY 相邻有效收盘报价计算简单收益率，以首个收益率初始化，再按 `s[t] = α × r[t] + (1 − α) × s[t−1]` 逐笔更新。一日收益率预测为最新平滑值。预测为正时将资金转入 UUP 多头，预测小于等于零时转为不计息美元现金。信号每日更新，重复方向维持原仓位。常持 UUP 为策略基准，采用相同的开盘买入、费用及分配处理。UUP 通过美元指数期货取得对六种货币的美元敞口，成分币不含里拉。两者的联系是本实验提出的跨资产假设。[UUP 的 SEC 披露，公开文件，未注明再利用许可](https://www.sec.gov/Archives/edgar/data/1371571/000156459022036650/uup-10q_20220930.htm)

## 开源同类实现

- **statsmodels 简单指数平滑示例（BSD-3-Clause）**。对比了固定 α 与自动估计 α 的调用及其水平预测。本实现采用论文给定系数和首个观测初始化，在新报价到达后递推更新，并接入独立的开盘成交模拟。参考思想，未复制代码。[官方教程](https://www.statsmodels.org/stable/examples/notebooks/generated/exponential_smoothing.html) · [GitHub 示例](https://github.com/statsmodels/statsmodels/blob/main/examples/python/exponential_smoothing.py) · [PyPI](https://pypi.org/project/statsmodels/)
- **R forecast 的 `ses()`（GPL-3）**。阅读了以 ETS(A,N,N) 实现的优化初始化路径和水平平滑的简单初始化路径。本实现使用固定 α、简单初始化和逐日更新。参考模型说明，未复制代码。[GitHub 实现](https://github.com/robjhyndman/forecast/blob/master/R/HoltWintersNew.R) · [许可声明](https://github.com/robjhyndman/forecast/blob/master/DESCRIPTION)
- **yfinance（Apache-2.0）**。使用已安装包的公开接口获取日线，并依据其文档区分原生 OHLC 与含分红调整的收盘价。[GitHub](https://github.com/ranaroussi/yfinance) · [价格调整文档](https://ranaroussi.github.io/yfinance/advanced/price_adjustment.html)
- 原论文的交易回测复现包为 none found。检索覆盖论文题名、作者、arXiv 编号、GitHub、PyPI 与 QuantConnect／Quantopian 笔记本，关键词包括 `"2302.08897" "Sarkandiz" github replication code`、`USDTRY exponential smoothing notebook walk forward`、`USDTRY simple exponential smoothing QuantConnect Quantopian` 和 `statsmodels SimpleExpSmoothing PyPI`。

## 数据与执行

- **公开数据。** Yahoo Finance 日线由 yfinance 下载。USDTRY=X 提供汇率信号，UUP 提供开盘、收盘和现金分配数据，BIL 提供超额夏普的参考日收益。下载表未经策略筛选即序列化为 CSV，原样缓存于 `data_cache/`，每个文件首行保留 UTC 抓取时间。运行会复用同日期范围、同标的的快照。
- **日期。** 从 2014-01-01 开始读取行情，以 2014–2015 年数据预热，不产生报告期前的仓位。IS 为 2016-01-01 至 2023-12-31，OOS 为 2024-01-01 至 2025-12-31，以实际美国交易日计量。样本外沿用样本内的期末仓位和平滑状态。
- **可用性与信号滞后。** 外汇日线使用供应商日期标签，并保守地从下一日历日的美国收盘决策起使用，因此同日期外汇收盘不会进入该日决策。美国交易日之间继续处理已完成的外汇日线，按可用时间对齐。满足条件的决策在下一美国交易日开盘执行。没有宏观数据输入或公告时间回填。
- **成交与调整。** UUP 使用 `auto_adjust=False` 的开盘和收盘，按当日开盘价和滑点计算成交价及可买单位。每边计 5 基点费用及 5 基点滑点，允许碎股，买入额预留费用，现金余额始终非负。除息日的分配计入上一交易日持仓，其后按收盘价估值。Yahoo 的 OHLC 已处理拆分，程序遇到 UUP 样本内拆分就停止以核查价格和分配单位。BIL 的调整收盘价仅用于事后计算参考收益，USD/TRY 使用原生收盘价。
- **指标。** 年化按每年 252 个交易日。超额夏普使用策略减去 BIL 的配对日收益及其标准差。换手为逐笔按未计滑点的开盘价计算的名义金额占成交前组合价值的比例之和，买入和卖出分别计笔。期末未平仓头寸以收盘价计值。

在本目录执行

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视自检

`PARAM_COMBOS_TRIED: 4`，包括 α = 0.026 的正式设定，以及三个仅运行于 IS 的设定。灵敏度检验分别使用 α = 0.020 和 0.035。成本压力检验保留正式 α，将每边费用和滑点各提高到 15 基点。正式结果始终取配置中的论文 α 与基准成本。

- **信号及发布时间。** 平滑仅递推已发生的汇率收益，按日历缓冲对齐美国收盘，再滞后一场执行。开盘成交数量与过滤信号不依赖成交日收盘价。
- **拆分和复权。** UUP 以开盘 OHLC 确定成交，现金分配以除息日事件记入旧仓。含未来分红调整因子的 BIL 价格仅作为事后风险参考，不参与方向和数量计算。
- **时间划分。** 论文给定系数贯穿正式样本，无全样本优化。稳健性循环截断至 IS 年末，OOS 只递推当时已可用的汇率数据。

## 已知缺陷与局限

- 无独立非作者审查
- 标的和日期为事后固定选择。固定在完整样本中仍存在的 UUP 与 BIL 有标的选择及幸存者偏差，无法反映退市基金或同类基金的经验。IS/OOS 划分亦属回溯性设计，IS 部分日期早于论文发表，不能视为当时可实施的历史记录。
- USD/TRY 是信号，持有的资产为美元指数基金。因此结果受六种成分货币、美元指数期货展期、基金费用及跟踪误差影响，无法推断直接做多 USD/TRY 的成绩。模型未模拟外汇隔夜利差、货币兑换、资本管制或危机执行条件。
- 平滑后预测若长时间保持正值，策略会延续 UUP 敞口，期间的收益主要反映基金本身。策略与常持基准累积的现金分配不同，也会使两者的收益略有区别。
- 行情快照可能包含供应商更正或缺口，没有逐日历史版本或实际发布时刻。FX 日期缓冲是保守假设，休市或缺值时延续最近可用的平滑值。BIL 复权收益也可能被供应商更正。
- 开盘成交假设忽略拍卖容量、队列、碎股约束、实际价差和随市场变化的冲击。分配按除息日计入现金，实际到账时间可能不同，且持有期间不自动再投资。现金利息、税费与交收约束未建模。
- 本实验采用更长的 Yahoo 样本及逐日更新，未复现论文的数据供应商、原训练测试窗口、RMSE 拟合、ARIMA／Holt／朴素预测对照及单位根、结构断点、ARCH 和杠杆效应诊断。简单平滑给出水平预测，无法单独判定长记忆或状态变化。汇率预测误差与跨资产收益对应不同的研究问题。

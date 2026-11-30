# 1144_ tail_risk_forecasting_with_semi_parametr

## 研究思路

以 SPY 的隔夜跳空、日内振幅和近期下尾收益估计下一可持有区间的条件 VaR。当预测损失高于自身近期水平时减至零仓位，其余时间持有 SPY。现金按零息计，BIL 仅用于计算超额夏普比率。基准为 SPY 买入并持有。

## 论文来源与实现范围

《Tail risk forecasting with semi-parametric regression models by incorporating overnight information》，Cathy W.S. Chen、Takaaki Koike、Wei-Hsuan Shau，2024。预印本采用 arXiv 非独占分发许可 1.0。 [论文](https://arxiv.org/abs/2402.07134) · [全文](https://arxiv.org/html/2402.07134v1) · [期刊版本](https://doi.org/10.1002/for.3090)

论文第 2–4 节在当日开盘后使用当天隔夜跳空、上一交易日的实现波动率和递推风险状态，对上一交易日收盘至当日收盘的收益估计 VaR 和预期损失（ES）。隔夜跳空的正负方向分别建模。作者采用非对称拉普拉斯似然和自适应贝叶斯 MCMC，逐步滚动预测，并用分位数覆盖、动态分位数检验和 VaR–ES 联合评分比较模型。原样本来自 Oxford–Man Realized Library，覆盖纳斯达克综合指数、DAX、恒生指数和日经 225。样本内为 2011-01-03 至 2017-12-31，样本外为 2018-01-02 至 2022-06-28。 [论文全文](https://arxiv.org/html/2402.07134v1)

本实现保留跳空的非对称输入、波动特征与逐步预测。具体输入为当日正负隔夜对数收益幅度、过去 20 个交易日的 Parkinson 波动率和过去 63 个交易日的收盘收益经验下尾分位数。使用滚动 504 个已完成标签拟合无正则化线性分位数回归，每 21 个交易日重估。收盘时估计下一次执行开盘至随后的开盘的收益下 5% 分位数，将其相反数截断为非负损失 VaR。风险阈值取此前 252 个预测值的第 80 百分位，排除本次预测。信号按日更新，超阈值时切换为现金。SPY 与日线振幅分别替代原文四个指数与高频中位实现波动率，经验下尾分位数替代递推 VaR。仓位规则、分位水平、窗口和成本为本研究设定。

## 开源同类实现

以论文题名、`2402.07134 replication code`、`RES-CAViaR-oc GitHub`、`CAViaR quantile regression VaR Python/PyPI` 和 `CAViaR quantile regression VaR QuantConnect Quantopian notebook` 搜索作者代码、复现包、教程和社区示例。未找到作者公开的 RES-CAViaR-oc 实现。

- `yatshunlee/CAViaR`（BSD-3-Clause）。查阅了分位数风险递推与频率估计，借鉴正负冲击分开建模和按时间推进预测的思路。本实现使用当天已结束的隔夜收益、基于日线的波动代理和滚动经验分位数，通过线性回归估计条件分位数。 [项目](https://github.com/yatshunlee/CAViaR)
- scikit-learn `QuantileRegressor`（BSD-3-Clause）。查阅了分位数损失的线性规划实现，直接调用已安装的估计器，设定 `alpha=0` 与 HiGHS 求解器。逐步时间切片和开盘执行由本项目实现。 [接口](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.QuantileRegressor.html) · [实现](https://github.com/scikit-learn/scikit-learn/blob/main/sklearn/linear_model/_quantile.py)
- statsmodels 分位数回归教程与 PyPI 包（BSD-3-Clause）。参考教程中不同条件分位水平的设定。回测采用线性规划求解，教程中的估计与展示代码未移植。 [教程](https://www.statsmodels.org/stable/examples/notebooks/generated/quantile_regression.html) · [PyPI](https://pypi.org/project/statsmodels/)
- QuantileModels（GPL-3.0-or-later）、quantileVaR（GPL-2 或 GPL-3）和 dynquant（未找到许可证）。这些 R 项目分别涵盖自回归分位数、VaR 回测或混频建模，作为 CAViaR 方法范围的参考。 [QuantileModels](https://cran.r-project.org/web/packages/QuantileModels/index.html) · [quantileVaR](https://github.com/steinarv/quantileVaR) · [dynquant](https://github.com/jstriaukas/dynquant)
- QuantConnect 社区示例（未找到代码复用许可）展示了基于小时行情波动的 VaR 风控。这里只查阅了公开页面，本实现的模型、行情与成交逻辑独立。 [社区示例](https://www.quantconnect.com/terminal/processCache/?request=embedded_backtest_24b53666be948d9d2aa03a6b00c93647.html)

上述材料用于研究与库调用。策略代码独立实现。

## 数据、执行与复现

- 数据来自 Yahoo Finance 公开日线，由 yfinance 获取 SPY 和 BIL 的 OHLC 与公司行动字段。2007-06-01 起下载并预热。`data_cache/` 保留完整 yfinance 表的原样 CSV 序列化，首行记录 UTC 下载时间。 [yfinance（Apache-2.0）](https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt)
- 回测从 2011-01-03 至 2022-06-28。样本内最后一个交易日为 2017-12-29，样本外从 2018-01-02 开始。两个区间沿用一条模拟路径，切分日延续已有仓位。
- 成交时点为信号收盘后的下一交易日开盘。买入按成交日开盘价加滑点和费用计算分数单位数量，用尽可用现金。卖出数量来自此前仓位，按开盘价减滑点与费用结算。买卖单边手续费 2 bps、滑点 5 bps。持仓按日终价格计值，末日保留当时仓位。基准同样支付样本首日开盘建仓的费用和滑点。
- 使用 Yahoo 已拆股调整的 OHLC。每笔分红及资本利得分配从除息日开盘按当时价格向前复投。模型和模拟使用由此生成的总回报价格单位，高低价比率在同日复投因子下不变。
- 运行 `config.yaml` 的正式参数与五组样本内敏感性检查，共 `PARAM_COMBOS_TRIED: 6`。单独将下尾概率改为 4% 或 6%，将风险阈值改为第 75 或第 85 百分位，另做手续费和滑点翻倍的压力测试。变体数据在样本内末日截断，正式参数保持预先指定。
- 年化使用 252 个交易日。超额夏普以策略每日收益减 BIL 同日总回报后计算。换手率为开盘时成交名义额占成交前资金市值的比例按日年化。成交次数按单边变更计。

在策略目录运行以下命令。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 前视偏差自查

- 信号及成交量。交易日 `t` 的收盘信号向后移动一个交易日，数量只用执行开盘价、当时现金与上一仓位。执行日收盘价只用于日终计值。
- 数据可用时间。当天开、高、低、收价最晚到收盘后才进入特征。默认标签用 `t+1` 至 `t+2` 的开盘回报。每次拟合只纳入结束开盘已发生的标签。BIL 同日回报仅参与事后评价。
- 拆股及复权。仅使用拆股调整的报价、当期及之前除息事件和相应的比例。未来拆股造成的共同缩放在比例中抵消。历史行情和公司行动的供应商修订属于数据版本风险。
- 样本隔离。敏感性路径只读预热和样本内日线。正式规格预先固定。样本外系数按时间滚动，可以使用届时已观测的样本外标签，且每次估计仅使用此前滚动窗口。改变切分日及之后的行情和分配数据后，此前预测、仓位目标和模拟收益保持一致。

## 已知缺陷与局限

- 无独立非作者审查
- SPY 与 BIL 为事后指定且留存至今的 ETF，未覆盖退市基金或完整历史可选集合。结果依赖美国大盘股和该样本的市场状态，具有资产选择和存续偏差。
- 分割点沿用论文的历史日期，属于回溯式样本外评估。正式规格与成本为本次研究事先指定，在其他市场或未见的后续时段仍有不确定性。
- 日线振幅只能近似日内波动，线性条件分位数缺少原文的自回归 VaR 递推、系数约束、贝叶斯估计与 ES。未复现论文的四地比较、模型检验、覆盖检验或联合评分。VaR 阈值衡量相对风险，不能限制极端损失的幅度。
- 次日开盘切换无法避开成交前的隔夜跳空。模型可能错过恢复行情，风险持续上升时滚动阈值也会随之上升。尾部训练样本有限，系数易受市场结构变化影响。
- 分数单位、按开盘价附近一次成交、固定滑点和即时现金可用是简化假设。未模拟税费、交割延迟、开盘流动性或市场冲击。现金不计息，BIL 的净值波动和基金费用也使它只适合作为近似参照。
- 除息日开盘立即复投简化了分配支付时点。Yahoo 历史快照可能被修订，公司行动不是逐时点版本，小幅行情修订会改变阈值附近的仓位决策。

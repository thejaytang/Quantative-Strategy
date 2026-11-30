# 987 马来西亚股票的 Markowitz 与单指数模型比较

状态为 **已回测，待审查**。本项目用于研究组合协方差估计。

## 论文与策略思路

Zhang Chern Lee, Wei Yun Tan, Hoong Khen Koo, Wilson Pang（2024）。*Comparison of Markowitz Model and Single-Index Model on Portfolio Selection of Malaysian Stocks*。论文许可为 CC BY 4.0。[arXiv 原文](https://arxiv.org/abs/2401.05264)

论文使用 2013 年 1 月至 2023 年 8 月的日收盘价，取每月首个交易日以形成月频收益。作者用 Excel Solver，在五种权重约束下对比最小方差、最大夏普组合及其有效前沿，并用全样本平均马来西亚一个月定存利率计算夏普比率。论文讨论了单指数模型降低估计量数量的优点，也指出十只股票与一个指数的规模限制了比较结论的外推。[论文全文](https://arxiv.org/pdf/2401.05264)

本实现沿用论文列出的十只股票和 KLCI，保留月初观测和多头最小方差目标。每月用最近 60 个完整月度收益估计各股对 KLCI 的含截距 OLS 回归。协方差由市场方差乘以 beta 外积，再加上各股残差方差的对角矩阵。Markowitz 基准使用股票收益的样本协方差矩阵。两者使用相同的股票池、估计窗、多头全额投资约束与成交规则。KLCI 在本实现里只作为市场因子和交易日历。

## 开源同类实现

- **PyPortfolioOpt（MIT）**。阅读了 `sample_cov` 和 `EfficientFrontier.min_volatility`，参考了将协方差估计与多头最小方差求解分开的做法。本实现逐月重新估计协方差，用 SciPy 求解权重，再将权重送入滞后成交仿真。[GitHub](https://github.com/PyPortfolio/PyPortfolioOpt) · [协方差源码](https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/risk_models.html) · [优化源码](https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/efficient_frontier/efficient_frontier.html) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- **Riskfolio-Lib（BSD-3-Clause）**。阅读了 `risk_factors` 的因子项与对角残差项。本实现固定一个 KLCI 因子，用中心化 OLS 直接估计 beta 和残差，并固定使用样本方差。[源码](https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/riskfolio/src/ParamsEstimation.py) · [PyPI](https://pypi.org/project/riskfolio-lib/)

以上项目仅作方法参考，策略和回测代码独立编写。以论文全名、`2401.05264`、`replication code` 和 `Excel spreadsheet` 查找作者随附代码及复现包，结果为 `none found`。另检索了 `QuantConnect Quantopian mean variance portfolio optimization notebook` 以比较同类教程。

## 数据、时点和成交

- 行情全部来自 Yahoo Finance 的免费日频数据，通过 `yfinance` 下载。股票代码见 `config.yaml`。`^KLSE` 是马来西亚市场因子，`^IRX` 是美国 13 周国库券收益率代理。下载窗口从 2013-01-01 开始，日线原表序列化为 CSV 保存到 `data_cache/`，首行标明抓取时间。[Yahoo Finance](https://finance.yahoo.com/)
- 报告样本为 2024-02-02 至 2026-10-30。样本内截至 2025-06-30，样本外从 2025-07-01 开始。首个信号晚于论文公开日，之前的价格只用于滚动估计。样本外延续切分日前的组合状态。
- 每月在 KLCI 首个交易日收盘后，以当时的 `Adj Close` 月度比率计算信号。缺失值最多沿用前两个市场交易日的收盘标记，估计窗口仍有缺口则跳过信号。目标权重最早于下一马股交易日开盘执行，缺任一开盘价则延迟至可执行的开盘，新信号可以取代未成交的目标。
- 成交数量用股票的拆股调整开盘价、已有头寸和可用现金计算。开盘权益扣除卖出和买入的摩擦后才分配目标仓位。每边手续费为 15 bps，滑点为 15 bps。现金无息、无杠杆、允许零碎股。收盘估值优先使用拆股调整收盘价，缺失时使用当日开盘价或最近估值。现金股息按前日仓位在除息日收盘计入，可供随后交易日使用。
- 策略以马币计价，`^IRX` 只用于报告超额夏普。每个马股收盘到收盘的区间，取区间起点所在马股交易日之前的最近美国收盘报价，按 91 天贴现票据和实际跨越日数换算区间收益。普通夏普以零为基准。年化采用 252 个交易日，换手率为双边成交额占开盘权益的比例再年化，成交笔数按各股非零模拟成交统计。

## 复现与稳健性

在策略目录运行以下命令。有缓存时直接使用该快照，冷启动从 Yahoo Finance 获取日线。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

程序输出样本内、样本外及全样本指标，以及同规则的 Markowitz 基准指标。最后一行 `RESULTS_JSON` 使用配置中的单指数默认组合，`benchmark` 为 Markowitz 全样本指标。

`PARAM_COMBOS_TRIED: 5` 包括两个默认模型、48 与 72 个月两个窗口，以及手续费和滑点均加倍的一种压力情景。后三项仅在样本内运行。60 个月的默认窗口随候选方案预先固定，样本外结果没有参与规格选择。

## 前视偏差自查

- **信号与成交**。逐月估计窗只取信号日及之前的月初收益。分别扰动开仓日和后续调仓日的收盘价及股息，当天开盘成交数量、费用后的现金与换手均保持一致。仿真检查了开盘成交后的非负现金。
- **可用时间**。美国短券报价严格滞后使用。马股月初收盘才形成信号，当日股息在开盘成交阶段之后入账。逐日核对了短券序列的美国观察日早于马股区间起始日。
- **拆股与复权**。信号使用同一股票的历史复权价格比率，晚于信号日的统一比例调整在比率中抵消。成交与估值使用相同的拆股调整份额单位，另计已记录的现金股息。检查了截断历史重设价格和股息尺度时结果的一致性。
- **样本分离**。分别在样本内边界和样本外中途截断原始行情，两个模型截至各边界的结果保持一致。滚动估计使用当时可见的历史月度数据，稳健性组合只生成样本内成交。

## 已知缺陷与局限

- 无独立非作者审查
- 股票池固定为论文列出的十股，历史估计仍以论文事后选出的成分为条件。回测从股票池已公开之后开始，未重建逐日指数成分、退市股和历史可选股票池，存在幸存者与选股偏差。
- 样本切分是回顾性设置，样本外窗口较短，未经前瞻实盘检验。两模型的对照只覆盖同一个小规模马股组合，个股与行业集中度仍可很高。单个市场因子忽略残差间的相关性，可能低估行业共振或压力期风险。
- 开盘成交按报价和固定摩擦估算，允许零碎股及卖出资金即时用于买入。未逐笔建模开盘竞价、成交量约束、市场冲击、整手要求、交易税费、结算约束及实际股息付款日。
- Yahoo Finance 提供抓取时更新的历史快照。日线、股息和复权记录可能被更正，缺失报价可能导致信号和估值滞后。数据缺少逐时点历史版本。KLCI 是价格指数，股息处理与个股收益序列不同。
- 本实现只对照多头最小方差。论文的最大夏普组合、其余独立约束情景、指数入组合、有效前沿、资本配置线与固定马来西亚定存利率均未复现。`^IRX` 是美元短券利率代理，超额夏普没有做汇率或货币期限匹配。[论文全文](https://arxiv.org/pdf/2401.05264)


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

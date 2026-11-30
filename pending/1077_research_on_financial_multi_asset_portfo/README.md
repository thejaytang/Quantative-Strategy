# 1077 跨资产 ETF 波动率预测与风险平价

研究状态为已回测，待审查。策略编号为 `1077_research_on_financial_multi_asset_portfo`，来源候选为 C526。

## 论文与策略

Fu Lei, Ge Shi，2024，*Research on Financial Multi-Asset Portfolio Risk Prediction Model Based on Convolutional Neural Networks and Image Processing*。 [arXiv 原条目](https://arxiv.org/abs/2412.03618)

原文描述了 2000–2022 年的股票、债券、商品和外汇样本，另纳入新闻和社交媒体情绪及宏观数据。作者把每 10 日的特征转换为 32×32 热图，用五层 CNN 预测波动率和资产风险，按 70%、15%、15% 划分训练、调参和测试集，并考察 2008 年与 2020 年的压力期。条目因署名争议撤回，当前版本无许可。与候选署名一致的 v2 全文采用 arXiv 非独占分发许可。 [v2 全文](https://arxiv.org/pdf/2412.03618v2) · [许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

策略沿用跨资产风险预测的思路。四只美国 ETF 分别代表美股（SPY）、长期美国国债（TLT）、黄金（GLD）和做多美元指数（UUP）。每月用近 60 个交易日的日总回报估计相关矩阵，向单位矩阵收缩 10%。对每只 ETF 的 60 日滚动已实现波动率取对数，用最新 252 组滞后观测拟合 AR(1)，将系数限制在 ±0.99。逐步预测接下来 21 个交易日的对数波动率，将其转换为日方差，再对 21 日方差取均值并开平方。以预测波动率重标相关矩阵，求解四项方差贡献相等的纯多头权重。组合无杠杆，不做空。

AR(1)、相关矩阵收缩、ETF 筛选及等风险贡献配置均为公开数据改编。论文的图像编码、CNN、情绪和宏观因子、原始样本、压力期检验及预测误差比较均未复现。

## 开源同类实现

用完整论文标题与 `2412.03618 github code replication` 搜索作者代码和复现包，未找到对应实现。另搜索 `risk parity ETF walk forward forecast realized volatility autoregression`、`riskparityportfolio PyPI` 和 `QuantConnect risk parity ETF portfolio construction model LEAN`。各参考仅用于理解方法，策略代码为独立编写。

- **riskparity.py（MIT）** 实现了基于协方差和风险预算的凸优化及坐标下降。我用其等风险贡献条件核对求解目标。本策略用 SciPy 在相关矩阵上求解，再按预测波动率还原权重，并内置月度交易模拟。 [GitHub](https://github.com/convexfi/riskparity.py) · [求解器源码](https://github.com/convexfi/riskparity.py/blob/main/src/riskparityportfolio/vanilla.h) · [PyPI](https://pypi.org/project/riskparityportfolio/)
- **portfolio-construction-risk（MIT）** 提供了滚动估计、权重漂移和换手收费的对照。其示例每 21 个交易日配置并按日收益近似执行。本策略按自然月末收盘生成权重，以后续实际开盘价定量，分开处理旧仓隔夜变动、卖出所得、买入成本和新仓日内变动。 [GitHub](https://github.com/marius-stos/portfolio-construction-risk) · [回测源码](https://github.com/marius-stos/portfolio-construction-risk/blob/main/portfolio_risk/backtest.py) · [优化源码](https://github.com/marius-stos/portfolio-construction-risk/blob/main/portfolio_risk/optimizers.py)
- **Riskfolio-Lib（BSD-3-Clause）** 提供多种风险度量的风险预算示例。本策略用组合方差求解等风险贡献。 [GitHub](https://github.com/dcajasn/Riskfolio-Lib) · [PyPI](https://pypi.org/project/riskfolio-lib/)
- **QuantConnect LEAN（Apache-2.0）** 的优化器用历史收益构造风险平价权重。该实现仅供阅读。本策略独立从预测协方差求权重，模拟执行由本地脚本计算。 [优化器源码](https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/RiskParityPortfolioOptimizer.cs)

## 数据与执行

- Yahoo Finance 通过 yfinance（Apache-2.0）取得公开日线与公司行动。五只 ETF 使用同一交易日历，缺失或不一致的日线触发错误。每只 ETF 的 yfinance 原始返回表完整序列化为 CSV，保存在 `data_cache/`，首行为 UTC 抓取时间。输出的 `DATA_FETCHED_AT` 取所用快照中最早的时间。 [Yahoo Finance](https://finance.yahoo.com/quote/SPY/history/) · [yfinance](https://github.com/ranaroussi/yfinance)
- 2008–2009 年仅用于预热。报告区间为 2010-01-04 至 2025-12-31，IS 截至 2018-12-31，OOS 自 2019-01-02 起。组合跨样本边界持续持有。BIL 的日总回报只用于计算超额夏普。基准为同一资产池的月度等权组合，沿用相同执行和成本，`RESULTS_JSON` 的基准项报告全样本。
- 每月最后一个交易日收盘后确定目标权重，默认在下一交易日开盘按当时的价格和可用资金定量。先卖后买，买入金额按可用资金缩放。每笔买卖按其开盘成交额分别扣 5 个基点交易成本和 5 个基点滑点，余额计零利息，期末按收盘估值。
- 价格使用 `auto_adjust=False` 的 Yahoo 拆分调整开盘和收盘。现金分红及资本利得分配视作除息日开盘按该开盘价自动再投入，仅计入前一日已有的份额。持仓、成交量和估值统一使用拆分调整后的份额单位。
- 夏普用日收益均值和样本标准差，超额夏普用扣除 BIL 同日收益后的序列。年化使用 252 个交易日。换手为每日买卖成交额之和除以开盘组合价值后年化。单个标的的一次模拟买卖计为一笔。

在本目录运行一条命令。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视检查

- `PARAM_COMBOS_TRIED: 5`。默认配置之外，样本内运行了 45 日窗口、75 日窗口、以历史样本协方差取代自回归预测，以及成本和滑点各加倍四个变体。等权基准没有调参。正式输出使用配置文件中预先设定的默认参数。
- **信号滞后**。波动率、相关性和 AR 拟合最晚使用信号日收盘。成交日的收盘价只用于估值及后续信号。成交数量使用后续开盘价和当时可用资金。
- **数据发布时间**。模型仅使用已收盘的 ETF 日线和当时已发生的分配，未使用宏观数据或其他延迟发布指标。执行仅对已公告、当日生效的除息分配使用开盘再投入假设。BIL 不进入信号或仓位计算。
- **拆分与复权**。同一标的的拆分因子同比例改变价格和份额单位，不改变收益比或开盘成交金额。脚本不使用供应商的事后分红复权收盘计算成交数，也不重复施加拆分因子。
- **IS/OOS 隔离**。稳健性分支先截断样本再估计和模拟。正式模型在每个信号日以当时可见的数据更新 AR 系数，回看长度及其他超参数在运行前锁定。

## 已知缺陷与局限

- 无独立非作者审查
- ETF 由研究者事后固定选择，均覆盖整个样本，存在幸存者偏差和代理选择偏差。OOS 是回顾性时间切分，实际仅覆盖一组美国上市 ETF 与有限的市场状态。
- 模型假设能按开盘价成交，包括非整数份额。卖出所得可立即用于买入，交易成本和滑点按成交额的固定比例计收。模型省略了市场冲击、开盘竞价容量、价差波动、税费与结算约束。分配在除息日开盘自动再投，省略了实际到账延迟及再投费用。
- Yahoo 数据为事后快照，缺少按历史版本保存的报价和公司行动公告时间。供应商可能修订历史行情、拆分系数或分配。BIL 是超短债 ETF，仍有费用和价格波动。
- 对数波动率 AR(1) 用点预测转换方差，未修正对数变换偏差。近端相关性和边际波动率在急剧变化时可能失效。等风险贡献只对预测协方差成立，权重可能集中于低波动资产。TLT 有长久期风险，GLD 有金价风险，UUP 有美元期货及展期风险。
- 未复现原论文的数据、热图与 CNN、样本分割、基线统计检验和危机检验。原文缺少足以重建样本和核对数据发布时间的细节。当前回测用于评价 ETF 配置，无法判定论文所述的预测能力。 [论文全文](https://arxiv.org/pdf/2412.03618v2)

# 1103_implementing_portfolio_risk_management_a

在维持股票、国债、信用和黄金因子敞口边界的同时，按月调整跨资产 ETF 组合。以 60% SPY、40% IEF 为基准，策略将股票因子敏感度压在基准之下，并控制调整组合所增加的跟踪风险和交易成本。研究状态为已回测，待 Gatekeeper 审查。

## 论文与策略

Paul Alexander Bilokon（2023），*Implementing portfolio risk management and hedging in practice*。arXiv 非独占分发许可 1.0。 [论文](https://arxiv.org/abs/2309.15767) [许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/license.html)

论文第 5–10 节把组合风险表示为共同因子的敏感度与协方差之积，使用一阶近似估计方差，并把对称交易成本加入对冲问题。第 11 节讨论买卖成本不对称，第 12 节区分组合与对冲工具池，第 14–15 节用 CDS 和美国国债说明如何构造敏感度。论文未提供历史回测样本、实证参数或可直接复跑的收益序列。下述资产、样本和约束是本研究预设。 [论文全文](https://arxiv.org/abs/2309.15767)

每日总收益以期初拆股调整价为分母，以当日收盘价格变动和除息分派为分子。每月用截至信号日的 252 个交易日做带截距的滚动回归，解释变量为 SPY、IEF、HYG 减 IEF 及 GLD 的总收益，分别代理股票、国债、信用和黄金风险。风险矩阵由因子协方差和残差方差对角阵组成，并线性缩放到 21 个交易日。

优化目标是组合预测方差、相对基准的预测跟踪方差，以及按信号日权重变动估计的对称交易成本之和。跟踪方差的系数为 1。以辅助变量表示绝对换手，通过 SciPy SLSQP 求解凸二次目标和线性约束。ETF 权重非负、总和为 1，单只上限为 60%。四个因子暴露区间依次为 ［0.30，0.50］、［0.20，0.75］、［−0.25，0.35］和［−0.15，0.25］。这些约束针对信号时估计的目标权重，持有期间的暴露可随价格和因子敏感度变化。

## 开源同类实现

在 arXiv、GitHub、PyPI 和研究笔记中搜索了 `2309.15767 Bilokon GitHub code replication CVXOPT hedging`、`"Implementing portfolio risk management and hedging in practice" GitHub notebook code replication`、`portfolio covariance tracking error turnover PyPortfolioOpt Cvxportfolio` 及 `QuantConnect Quantopian portfolio factor hedging research notebook`。未找到 C563 的独立复现包。

- **Cvxportfolio**（GPL-3.0-or-later）。阅读跨资产 ETF 和 Hello World 示例，参考了把协方差风险、交易惩罚、权重约束和基准放入同一研究流程的做法。本实现采用单期目标、可解释的 ETF 代理因子和固定的样本内敏感性检查。示例中的多期收益预测、股票成本模型、参数搜索方式及模拟器未移植。 [跨资产 ETF 示例](https://www.cvxportfolio.com/en/1.3.1/examples/etfs.html) [GitHub 示例](https://github.com/cvxgrp/cvxportfolio/blob/master/examples/hello_world.py) [PyPI](https://pypi.org/project/cvxportfolio/)
- **PyPortfolioOpt**（MIT）。阅读了事前跟踪误差和线性换手成本的目标函数，参考了用主动权重衡量方差及用绝对权重变化衡量成本的定义。本实现自行构造滚动因子协方差和约束，并按次日开盘价独立计算费用和成交量。 [目标函数文档及源码](https://pyportfolioopt.readthedocs.io/en/latest/_modules/pypfopt/objective_functions.html) [GitHub 源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/objective_functions.py) [PyPI](https://pypi.org/project/pyportfolioopt/)
- 另外检索了 **QuantConnect Research**（Apache-2.0）和 **Quantopian Factor Risk Exposure**（未找到明确的再利用许可）。前者有组合优化教学笔记，后者解释因子暴露及其对冲用法。两者仅用于检索。本研究自行下载 Yahoo Finance 行情，独立编写并运行策略。 [QuantConnect Research](https://github.com/QuantConnect/Research) [Quantopian 笔记](https://notebook.community/quantopian/research_public/notebooks/lectures/Factor_Risk_Exposure/notebook)

## 数据和回测

- **数据**使用 yfinance 下载 Yahoo Finance 免费日线和公司行动。组合股票池为 SPY、EFA、EEM、IEF、TLT、LQD、HYG、GLD。BIL 的当日收盘到收盘总收益只用于计算超额 Sharpe。首次运行将 yfinance 返回的整张原始表以 CSV 保存到 `./data_cache/`，文件首行记录 UTC 抓取时间，后续运行读取同一快照。 [Yahoo Finance](https://finance.yahoo.com/)
- **时间**从 2008-01-02 开始加载历史用于预热。样本内为 2010-01-04 至 2017-12-29，样本外为 2018-01-02 至 2025-12-31，日期为实际数据行对应的交易日。跨分界日延续原头寸与滚动估计。
- **信号和成交**只使用信号日及以前的收盘与分派数据。默认滞后一个交易日，在每月首个交易日开盘成交。开盘前旧头寸承担隔夜价格变动，成交数量只由当日开盘价、已产生的目标权重和当时可用资金决定；当日收盘只用于成交后估值。基准按相同频率与费用执行。
- **费用和滑点**为每笔买卖成交金额的 2 bp 手续费和 3 bp 滑点。模拟先卖后买，预留两项开支，并将买入限制在可用资金内。年化换手为每日买卖成交总额占开盘组合市值的比例的均值乘 252。成交笔数按每次调仓中的非零 ETF 成交分别计数。
- **价格口径**关闭 yfinance 的自动总收益复权和补修。开盘和收盘使用 Yahoo 给出的拆股调整价格。现金分红和资本利得分派按除息日计入开盘前已持有的份额，并在当日收盘后计入现金。当日开盘买入的份额不领取该笔分派；现金余额不计利息。全流程使用同一证券的拆股调整尺度，未用抓取日的 `Adj Close` 或未生效的分派来定信号或成交数量。

在本目录运行以下命令。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视自检

共运行 **6** 组策略参数。正式配置占一组。其余五组仅使用截断于样本内的数据，分别把风险估计窗口改为 210 或 294 个交易日、把股票因子上限改为 0.45 或 0.55，以及同时将费用和滑点翻倍。正式配置在回测前固定；样本内变体只用于敏感性报告。独立的 60/40 基准不参与参数试验。

- **信号滞后。** 按实际交易日向前索引，估计窗口和调仓前权重均结束于信号日收盘。修改成交日收盘的检查覆盖了信号、目标和成交数量。
- **数据可得时间。** 模型只用已收盘的 ETF 行情和截至信号日已发生的除息分派；不使用宏观数据、财报或事后公布的成分变化。BIL 当日收益在评估环节才使用。分派到账日的简化见下文。
- **拆股调整。** 检查按证券改变拆股调整单位时，持有收益和成交金额保持一致。这样后续拆股使旧价格及份额单位发生同比例变化时，不影响早期信号及组合收益。
- **样本隔离。** 检查官方路径在截断样本外数据后，样本内每日结果保持一致。滚动估计不做全样本拟合，稳健性变体不进入样本外。

## 已知缺陷与局限

- 无独立非作者审查
- ETF 工具池由研究时回看确定，固定使用今天仍有可用历史的基金，存在筛选和幸存偏差。样本内外分界为回顾性设定，样本外属于历史检验。
- Yahoo 日线、分派与拆股记录可能在事后修订或漏报，没有逐日历史快照可对照。策略使用所有 ETF 共同的报价日期；若供应商对整天均漏报，单靠该快照无法识别。
- 开盘模型假定可用各 ETF 的开盘价即时完成全部成交，允许碎股，并假定卖出资金即时可用。模拟采用固定比例费用与滑点，省略了开盘价异步、成交排队、冲击成本、部分成交和结算时差。现金分派在除息日直接进入模拟现金，省略实际派息等待、税费及应收款；现金也不计息。
- 论文的逐券定价敏感度、信用 DV01、利率曲线与逐券利差、非对称买卖费用、独立对冲工具池和日内场景均未复现。ETF 代理含久期、流动性及其它交叉暴露，尤其 HYG 减 IEF 只是信用代理。模型假设残差互不相关并线性缩放日度协方差，无法刻画尾部相关与暴露突变。多头及单只权重约束限制了能达到的对冲幅度。

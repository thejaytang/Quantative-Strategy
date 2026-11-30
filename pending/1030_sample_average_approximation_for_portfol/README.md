# 1030_ sample_average_approximation_for_portfol

研究用途。已回测，待审查。

## 研究思路与论文

**Sample Average Approximation for Portfolio Optimization under CVaR constraint in an (re)insurance context**，Jérôme Lelong、Véronique Maume-Deschamps、William Thevenot，2024。初版发表于 2024 年，方法与实验细节同时参照 2025 年修订版。预印本采用 arXiv 非独占传播许可。 [论文](https://arxiv.org/abs/2410.10239) · [修订版全文](https://arxiv.org/pdf/2410.10239) · [许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

论文第 2.1–2.2 节把 CVaR 上限写成关于阈值和超额损失的约束，用样本平均替代期望。第 3 节讨论收敛、解的唯一性与最优值的渐近分布，结论依赖独立同分布、可积性与可行域等假设，唯一性等结果还有额外条件。第 4 节对五个保险业务敞口做模拟，先用高斯样本与解析解对比，再用广义帕累托、对数正态和正态边际，比较独立、Gaussian copula 与 Clayton copula 的尾部依赖。实验采用 99% 置信度和重复抽样，样本量可达百万。 [论文第 2–4 节](https://arxiv.org/pdf/2410.10239)

本策略用 SPY、QQQ、IWM、TLT、GLD 的同步日度总收益构造历史情景，每月最大化组合样本平均收益。每个情景的损失为 `−r·w`，线性规划引入自由阈值 `z` 和非负变量 `u`，使 `u >= −r·w − z`，并要求 `z + sum(u)/(N*(1−α)) <= K`。沿用论文的 99% 置信度与盒约束思路。回看 252 个交易日，日度 CVaR 上限为 2.5%，每只 ETF 的目标权重上限为 40%，总目标权重至多 100%，剩余为零息现金。以上限额针对 ETF 组合事先设定。SciPy HiGHS 求解线性规划，不引入保险资本成本、保险负债或参数化联合分布。

## 开源同类实现

- **PyPortfolioOpt（MIT）**。阅读 `EfficientCVaR.efficient_risk`，交叉核对最大收益目标、CVaR 上限及每个情景的松弛变量。这里直接构造滚动稀疏线性规划，允许仓位权重和小于一，并自行模拟开盘成交。 [源码](https://raw.githubusercontent.com/PyPortfolio/PyPortfolioOpt/main/pypfopt/efficient_frontier/efficient_cvar.py) · [PyPI](https://pypi.org/project/pyportfolioopt/) · [许可](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE)
- **Riskfolio-Lib（BSD-3-Clause）**。阅读 `Portfolio.optimization` 中的 `upperCVaR`，交叉核对损失符号和尾部概率。该库以左尾概率表示 `alpha`，这里以置信度 `α` 表示，尾部概率为 `1−α`。这里固定使用同步历史情景和算术样本均值。 [源码](https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/riskfolio/src/Portfolio.py) · [PyPI](https://pypi.org/project/riskfolio-lib/) · [许可](https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt)
- **QuantConnect 论坛的 Mean CVaR Portfolio Construction Model**。页面未标明可复用代码的许可，仅供阅读。讨论中指出日度涨跌幅与一年平均涨跌幅混用的风险。这里把同一组逐日收益用于均值和尾部情景。 [论坛原帖](https://www.quantconnect.com/forum/discussion/11712/mean-cvar-portfolio-construction-model/p1)
- 作者代码及专用复现包未找到。检索词包括 `2410.10239 code github replication`、`Lelong Thevenot CVaR Sample Average Approximation code`、`portfolio CVaR efficient risk PyPI tutorial` 和 `QuantConnect Quantopian mean CVaR portfolio construction`。以上实现用于核对方法，策略代码独立编写。

## 数据与回测口径

- Yahoo Finance 免费日线及公司行动通过 yfinance 下载。下载区间为 2007-06-01 至 2025-12-31。首笔模拟成交前的数据用于预热。回测为 2008-10-01 至 2025-12-31。样本内截至 2018-12-31，样本外自 2019 年首个交易日开始并延续样本内收盘仓位。日期边界是回溯制定的。
- 下载使用 `auto_adjust=False`。开收盘价使用 Yahoo 的拆股统一口径。情景及 BIL 日收益以当日收盘加当日除息现金分配除以前收盘再减一。仿真将前收盘持有份额的分红和资本利得分配记入除息日收盘现金，避免用当日分配增加开盘购买力。持仓使用拆股统一单位，无需再乘拆股比率。缓存保留 yfinance 返回表中的全部代码和字段，CSV 首行记录 UTC 下载时间。
- 月初首个交易日按开盘价模拟成交，目标只依赖截至前一交易日收盘的数据。开盘按当时的价格和剩余现金定量，卖出后再买入。单边成本 2 bps，滑点 3 bps，均按成交名义金额扣除。收盘价用于当日估值及下一次信号。现金、隔夜仓位和新仓位分别记账，不加杠杆。
- 基准为相同 ETF 池的月初等权组合，沿用同样的开盘、分配和费用口径。超额夏普使用逐日收益减 BIL 日总收益后的均值和波动率，BIL 只参与事后统计。年化按 252 个交易日，换手为买卖金额之和按开盘交易前组合价值归一化后年化，交易笔数按每只 ETF 的非零成交计数。

## 复跑与稳健性

在此目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。配置在 `config.yaml`。首次下载后，同一证券池和日期区间会复用 `data_cache/` 中的快照。标准输出提供样本内、样本外、全期、基准和 `RESULTS_JSON`。

`PARAM_COMBOS_TRIED: 5`。含默认规格和四个样本内变体。风险上限分别试 2.0% 与 3.0%，另试 315 个交易日的回看窗和双倍成本、滑点。每次只改指定项。所有变体只运行到样本内截止日，默认参数由论文及配置预先固定。等权基准属于同口径比较，不计入策略参数组合数。

## 前视自检

- 信号滞后。情景窗口末日早于成交日，开盘定量只使用开盘价、前收盘仓位和当时现金。成交日收盘价只影响收盘估值与之后的信号。
- 数据可得时间。信号使用收盘后可知的日线与当日生效的分配信息，不使用带发布滞后的宏观或财报序列。除息现金在仿真收盘入账，BIL 同日收益仅用于事后指标。
- 拆股和复权。按 Yahoo 拆股统一价格取比率，分配仅计入对应除息日，不以事后复权的价格绝对水平定量。单次快照仍有供应商事后更正的风险。
- 样本内外隔离。稳健性仿真的输入截断于样本内末日。默认参数在初次回测前固定，样本外逐月更新时只观察当时已完成的历史日线。
- 用截断数据重放样本内，逐日结果与全期回测的样本内部分一致。变动成交日收盘或除息分配时，开盘成交量保持一致。按品种统一缩放价格与分配后，组合结果保持一致。

## 已知缺陷与局限

- 无独立非作者审查
- 固定 ETF 池由事后选定，包含持续存续的基金，存在存续偏差。SPY、QQQ 与 IWM 也共享美国权益风险。样本外分界为回溯设定，属于历史仿真。
- 252 日和 99% 置信度对应约 2.52 个尾部情景，单个极端日可能主导权重。样本均值噪声高，市场收益有相关性、厚尾和结构变化。论文对独立同分布情景、唯一性和收敛率的结论无法直接外推。日度 CVaR 上限约束的是调仓目标在历史情景中的风险，月内权重漂移和未来压力情景都可能导致更大亏损。
- 仿真假定观察到开盘价后可以按该价格成交。开盘价与线性费率简化了价差、成交容量、冲击、部分成交和不同品种间的成交时间差。允许模拟碎股、卖出收入立即可用和除息日收盘即收到分配，实际支付与结算可能更晚。现金记零息，未计税，月中权重可偏离目标。
- Yahoo 日线与公司行动为下载时快照，历史修订或企业行动漏记可能影响结果，且缺少逐日数据版本及事件公告时间。BIL 是可观察的短债 ETF 代理，包含基金费用和市场价格波动。
- 本研究省略保险敞口、资本费用、模拟分布与 copula、论文的百万样本模拟及理论推导，也未模拟保险监管资本。 [论文](https://arxiv.org/abs/2410.10239)

# 880_turnover_of_investment_portfolio_via_cov

已回测，待审查。

## 策略思路

在同一组跨资产 ETF 上运行四个纯多头子策略。绝对趋势配置高于 200 日均线的品种，横截面动量配置过去 126 日涨幅为正的前三名，低波动配置过去 63 日波动率最低的三个品种，第四个子策略配置全部风险资产。各子策略对入选品种按过去 63 日波动率的倒数分配，无入选品种时配置 BIL。子策略每个交易日更新，外层权重每月更新一次。各子策略的目标先汇总到 ETF 层面，同一品种的买卖意向相抵后按净额模拟成交。

## 论文与改编

Turnover of investment portfolio via covariance matrix of returns，A.V. Kuliga, I.N. Shnurnikov，2024。[论文页面](https://arxiv.org/abs/2412.03305) · [正文](https://arxiv.org/pdf/2412.03305) · [arXiv 非独占分发许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

论文用 Yahoo Finance 约 1,400 只高流动性美国股票的日度开高低收和成交量构建横截面子策略。2010–2014 年用于研究子策略，2018-01-02 至 2024-06-14 用于检验换手估计。作者以 250 日滚动样本协方差和单策略平均换手估计组合换手，并用等权双策略组合及 Sobol 权重组合，将估计值与交易抵消后的换手比较。定理要求各子策略的换手率与收益波动率之比相同，实证显示比值接近时估计通常更准确。[论文第 2、3 节](https://arxiv.org/pdf/2412.03305)

保留 250 日窗口和公式 (2.4) 的几何均值估计 `T₂(w) = geom_mean(τᵢ/σᵢ) × sqrt(wᵀΣw)`。`τᵢ` 是独立子策略每日开盘调仓换手的滚动均值，`σᵢ` 和 `Σ` 分别来自同期已实现的无摩擦子策略单日收益与样本协方差。每月最大化年化均值减去方差惩罚和 `252 × 单边摩擦率 × T₂(w)`。均值向各子策略的横向均值收缩一半，方差惩罚系数为 6，子策略权重和为 1，单个上限为 65%。这些设定和跨资产子策略是本回测的研究设定。回测另行输出估计误差，将月初估计与固定该月外层权重时各子策略模拟调仓的日度相抵换手比较，同时报告未相抵换手及各月换手波动比的最大最小比。

## 开源同类实现

- 原作者代码或逐式复现 `none found`。检索了 arXiv 论文页、GitHub、PyPI、教程、复现包以及 QuantConnect／Quantopian 笔记，使用 `"2412.03305" GitHub replication notebook`、`"Kuliga" "Shnurnikov" turnover implementation`、`turnover covariance Kuliga Shnurnikov QuantConnect Quantopian` 和 `portfolio turnover covariance alpha internal crossing PyPI` 等检索词。
- PyPortfolioOpt（MIT）。阅读了二次效用和换手成本目标，用作比较均值–方差效用与名义交易金额的参考。本实现用论文的 `T₂` 估计子策略层的预期摩擦，再用各 ETF 的净名义成交金额扣减实际模拟成本。代码独立编写。[源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/objective_functions.py) · [许可](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- Cvxportfolio（GNU GPL v3）。阅读了交易成本和模拟器，参考决策所用历史数据与成交成本结算分开的做法。本实现采用日线开盘估值、简单的比例摩擦和买入缩放。代码独立编写。[成本源码](https://github.com/cvxgrp/cvxportfolio/blob/master/cvxportfolio/costs.py) · [模拟器源码](https://github.com/cvxgrp/cvxportfolio/blob/master/cvxportfolio/simulator.py) · [许可](https://github.com/cvxgrp/cvxportfolio/blob/master/LICENSE) · [PyPI](https://pypi.org/project/cvxportfolio/)

## 数据、成交和样本

- 通过 yfinance 从 Yahoo Finance 下载 SPY、QQQ、IWM、EFA、EEM、TLT、IEF、GLD、DBC、VNQ 和 BIL 的日线及公司行动。将客户端返回的原始表按 CSV 字节缓存，首行记录 UTC 下载时间。BIL 也用作超额夏普的短期国库券代理，SPY 买入持有作为独立基准。[Yahoo Finance](https://finance.yahoo.com/)
- 预热数据从 2007-06-01 起。正式样本为 2010–2025 年，IS 为 2010–2017 年，OOS 为 2018–2025 年。两段之间延续仓位和现金，基准在正式样本首个交易日开盘建仓，持有至样本结束。
- 信号使用截至前一个交易日收盘的价格。月初首次开盘应用新的外层权重，随后每日开盘按生效的外层权重汇总各子策略。开盘先按在手仓位和开盘价确定调仓金额，模拟卖出后用可用现金支付买入及费用。每边手续费 2 bp、滑点 3 bp，按开盘净成交额扣减。现金余额不计息。
- `auto_adjust=False` 保留 Yahoo Finance 的拆股口径 OHLC 与分派记录。用上一日收盘价及当天开盘前已知的除息分派更新前向累计因子，同时调整当日开盘与收盘。拆股已反映在 Yahoo Finance 的历史报价中，避免重复调整。分红与资本利得分派按总回报口径再投资。成交量、当日收盘和之后的分派均不参与开盘数量计算。
- 换手为买卖双边净成交额之和除以开盘组合价值后按 252 日年化，成交笔数按有效 ETF 净成交计数。夏普使用每日收益，超额夏普用每日策略收益减同期 BIL 总回报后计算。样本首日的策略、基准和 BIL 统一从开盘计收益。

## 复现与敏感性

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

共运行 5 个参数组合。默认规格给出 IS、OOS、完整区间及 SPY 基准的 `RESULTS_JSON`。另运行 200 日窗口、300 日窗口、移除 `T₂` 惩罚和每边手续费与滑点均提高至 10 bp 共四种比较，只跑 IS。默认规格在运行前固定。

## 前视自查

- 信号与成交。子策略目标和月度协方差、换手率估计均截止于生效开盘至少一个交易日前。开盘定量使用旧仓、现金和当日开盘，随后才按当日收盘计价。
- 数据可得时间。使用交易所日线价格和开盘前已知的当天除息事件。无宏观发布日期、财报发布日期或事后回填的预测特征。BIL 的当日回报只在事后绩效计算中作为比较序列。
- 拆股与分派。前向调整只累计已经发生的除息事件。未来拆股在 Yahoo 数据中形成的历史比例重标度会在同一品种的收益率、价格相对均线及开盘名义金额比值中约去。源数据仍有事后更正风险。
- IS 与 OOS。敏感性仿真截止于 IS 最后一个交易日，正式默认规格贯穿两个区间。OOS 仅用当时可见的历史滚动更新，不参与调参。
- 将样本外价格和后续分派改写后，样本内路径逐日相同。将首个样本外成交日的收盘价改写后，该日开盘目标与成交单位仍相同。另对照了 EEM、BIL 的历史拆股和正式规格每次成交的现金与费用。

## 已知缺陷与局限

- 无独立非作者审查
- ETF 池为事后固定的现存品种，存在幸存者偏差和品种选择偏差。各资产类别的实盘可用范围、历史退市品种及基金交易限制未逐日重建。
- IS／OOS 为回顾性切分。模型规格与市场覆盖均由研究者定义，OOS 不能替代未来独立样本。
- 论文研究约 1,400 只美国股票上的中性横截面子策略，采用等权双组合及 Sobol 组合评估换手预测。本实现使用纯多头跨资产 ETF 子策略，未复现论文的因子加工、逐股样本、各估计式对比或大规模订单抵消实验。换手与波动率之比相等是论文模型精确成立的必要条件，本组合未强制满足该条件。比值分散、相关性变化和月度权重调整均可能增加预测误差。[论文](https://arxiv.org/pdf/2412.03305)
- 外层效用以固定子策略比例估算日常换手，未直接预测外层变权引起的成交。换手估计诊断用无摩擦独立子策略的调仓名义权重，实际组合成交还受组合漂移、费用和现金约束影响。两个区间的平均估计均低于各子策略相抵后的模拟换手。样本均值和协方差对市场状态切换敏感。
- 日线开盘撮合使用分数单位、比例费用和滑点，并假定卖出所得立即可用于同一开盘买入。缺少开盘深度、成交排队、部分成交、结算时差、市场冲击、资金容量及交易税。以总回报单位模拟除息再投资，未模拟派息到账时差、税费和现金再投资成交。
- Yahoo Finance 的历史价格和公司行动可能事后更正。缓存固定本次下载的版本，无法重建各日实时可见的原始快照。BIL 只是收费的国库券 ETF 代理。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

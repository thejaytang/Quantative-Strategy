# 787_covariance_matrix_analysis_for_optimal_p

研究用途。已回测，待 Gatekeeper 审查。

## 论文与策略思路

**Covariance Matrix Analysis for Optimal Portfolio Selection**  
**Lim Hao Shen Keith**，**2024**。[arXiv:2407.08748](https://arxiv.org/abs/2407.08748)

有限窗口中，行业组合之间的共线性会使样本协方差矩阵的逆不稳定。论文第 3 节提出在精度矩阵的高斯准似然中，仅对非对角项施加岭或弹性网惩罚，收缩隐含的条件对冲关系。第 4–8 节用 1973 年 7 月至 2015 年 12 月的 Ken French 月度价值加权收益评估 17、30、49 个行业组合及 100、132 个含特征排序的组合。作者先用最初 120 个月确定惩罚强度，再固定参数，以 120 个月滚动窗口逐月估计。论文对缺失收益用前值填补，最大面板的样本协方差在窗口内秩不足，部分 Glasso 结果也受求解覆盖限制。论文报告了风险、夏普和换手，未把实际成交摩擦计入收益。本文仅采用该论文可用价格收益重做的估计方法，实证输入全部来自公开 ETF 行情。 [论文全文](https://arxiv.org/html/2407.08748v1) · [原论文数据说明](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html)

1. 每月用截至信号收盘的 126 个交易日日总收益率，按各资产在同一窗口内的均值和波动率标准化，得到样本相关矩阵 R。对精度矩阵 Θ 最小化 `tr(RΘ) − log det(Θ) + (2ρ/T) Σ(i≠j) Θᵢⱼ²`，其中 T 是窗口长度。保留式 (17) 的非对角岭惩罚，并用交替方向乘子法求解正定矩阵。
2. 将精度矩阵求逆，再按窗口内波动率恢复协方差量纲。用该协方差最小化组合方差，目标权重非负且总和为一。此处把论文的岭估计与第 6.1.5 节的只做多约束结合。
3. 126 日来自候选 C320 的日频设定。ρ 预先固定为论文表 6 的 17 行业组合取值 0.4，标准化与频率变化使其量纲和作用强度有别于原论文。在这个 ETF 样本上没有重新选参。弹性网、原论文的月频回测和允许做空的解析权重未移植。基准是同资产池的月度等权组合，使用相同日历和成交规则。

## 开源同类实现

作者代码及同论文复现包检索结果为 none found。检索覆盖 arXiv 代码入口、GitHub、复现包、PyPI、教程和 QuantConnect，关键词包括 `"Covariance Matrix Analysis for Optimal Portfolio Selection" "Lim Hao Shen Keith" source notebook replication`、`"2407.08748" github replication code`、`rags2ridges ridgeP ridge precision covariance`、`PyPortfolioOpt Ledoit Wolf min volatility tutorial`、`skfolio minimum variance Ledoit Wolf` 和 `QuantConnect MinimumVariancePortfolioOptimizer`。

- **rags2ridges（GPL-2.0-or-later）**。阅读了 `ridgeP` 源码及公式文档。其目标矩阵岭估计给出了对数行列式与全矩阵平方惩罚的谱解。参考这一数学关系推导每次正定更新。本策略另外进行只收缩非对角项的更新，使最终目标符合论文式 (17)。 [源码](https://github.com/CFWP/rags2ridges/blob/master/R/rags2ridges.R) · [公式文档](https://cfwp.github.io/rags2ridges/reference/ridgeP.html) · [许可证](https://github.com/CFWP/rags2ridges/blob/master/DESCRIPTION)
- **PyPortfolioOpt（MIT）**。阅读了 `min_volatility` 和 `ledoit_wolf` 的实现。借鉴风险矩阵估计与权重求解分开的结构。在每个滚动窗口独立估计，使用 SciPy 解带约束权重，并通过 scikit-learn 的 Ledoit–Wolf 作为样本内替代估计器。基准及模拟成交独立实现。 [优化源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py) · [风险估计源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py) · [PyPI](https://pypi.org/project/pyportfolioopt/) · [许可证](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE)
- **skfolio（BSD-3-Clause）** 与 **QuantConnect LEAN 教程**。前者提供多种协方差估计器和时间序列验证接口，后者介绍带目标收益约束的最小方差优化。这里将二者作为检索对照，权重目标仅使用风险矩阵，样本内敏感性按固定日期截断。 [skfolio PyPI](https://pypi.org/project/skfolio/) · [QuantConnect 优化器教程](https://www.quantconnect.com/docs/v2/writing-algorithms/algorithm-framework/portfolio-construction/supported-optimizers)

策略公式求解、调仓与评估均独立编写。

## 数据与样本

- 资产池由 9 只原始 Select Sector SPDR 和同时列在 2012 年招股书、2018 年服务协议附件中的 18 只 SPDR S&P 细分行业 ETF 组成。用预先公布的行业基金代理论文的行业组合，也避开以当前标普 100 成分股回填历史。固定发行人和基金类别、本地 Yahoo 历史覆盖、基金类别重组及存续差异仍可能带来样本选择和幸存者偏差。 [原始板块基金名单](https://www.sec.gov/Archives/edgar/data/1064641/000095012311101705/b89324a1nvcsr.htm) · [2012 年招股书](https://www.sec.gov/Archives/edgar/data/1064642/000119312512437488/d429564d485bpos.htm) · [2018 年附件](https://www.sec.gov/Archives/edgar/data/1064642/000119312518241260/d595761dex99hv.htm)
- 唯一行情来源为 yfinance 的公开日线与公司行动。SPY 提供同一交易市场的日线日期，BIL 只参与事后超额夏普计算。正式回测使用 `2026-11-27T18:51:44+00:00` 直接抓取的行情快照，保存在 `./data_cache/yfinance_74f1b35519327ea8.npz`。缓存缺失时通过 yfinance 下载。 [yfinance 下载接口](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 预热自 2018-08-08 开始。评价区间为 2019-05-02 至 2025-12-31，样本内截至 2022-12-30，样本外从 2023-01-03 起。跨分界延续头寸和滚动历史。样本外是时间切分的历史评价，起始时间早于论文公开。

## 成交与前视自查

- **信号滞后**。每月首个交易日收盘后，用当日及此前收益计算权重。默认下一交易日开盘成交，同一开盘的已有头寸市值和可用现金决定成交量。成交日收盘只用于收盘估值以及此后可用的信号更新。
- **数据可用时间**。基金名单在首次信号前已公开。信号使用已结束交易日的价格收益。现金分派在除息日生效，按当日开盘对原有头寸作合成再投资。BIL 同期收益只用于评估，无需宏观或财报发布日对齐。
- **拆股及复权**。以 yfinance `auto_adjust=False` 的拆股统一口径开收盘价为基础，用同口径股息及资本利得分派逐日向前构造总回报。拆股倍数无需重复应用，未来分派不会进入过去的开盘换算。历史报价和公司行动仍可能被供应商修订。
- **资金与摩擦**。每笔绝对成交额计入费用 3 bps 和滑点 5 bps，买卖均适用。按开盘价求解扣除摩擦后的可投入金额，现金逐日非负。模型使用分数单位、零利率现金和收盘市值，末日无强制平仓。
- **样本内外**。官方规格在运行前固定。每次协方差估计仅覆盖当时可见的窗口，稳健性测试只传入样本内行情。样本外走势不参与选择规格。

自查逐次核对了正式规格的信号窗口、开盘资金守恒和现金余额。对首个成交日收盘及其后分派的扰动未改变开盘成交量，对样本外行情的扰动未改变样本内日结果。另检查了拆股日价格连续性、计价单位缩放和除息日再投资的时点。

## 试验与风险

`PARAM_COMBOS_TRIED: 6`，包含一个正式规格、一个等权基准和四个仅用样本内数据的变体。样本内逐项测试 ρ 为 0.3 或 0.5、窗口延长到 168 日，以及改用 Ledoit–Wolf 协方差。各项独立相对默认规格变更。官方结果对应默认的 126 日、ρ 为 0.4 的岭估计。

高度重叠的行业风险及市场状态变动仍会影响协方差估计和权重。最小方差可能集中在防御性行业，仍承担股市和行业特定风险。开盘分数单位、固定摩擦及除息日合成再投资忽略税费、派息实际到账时间、流动性和冲击。公开数据覆盖与样本长度限制了对原论文高维结论的外推。

## 复现

在本目录运行以下命令。终端打印样本内稳健性、正式规格与基准分期指标，末行为 `RESULTS_JSON`，其中 `benchmark` 是全期等权指标。收益、波动和换手按 252 个交易日年化。超额夏普用逐日扣除 BIL 日总收益的序列计算，评价首日的 BIL 用开盘至收盘收益对齐。换手为买卖合计名义额占成交前开盘组合价值的比例之和，按交易日年化。成交次数按发生实质买卖的标的计数。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

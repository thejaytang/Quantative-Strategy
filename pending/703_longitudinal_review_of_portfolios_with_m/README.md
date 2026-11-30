# 703_ longitudinal_review_of_portfolios_with_m

任务 JOB-20261125-quant-strategy-burn，候选 C270。仅供研究，已回测，待审。

## 论文与策略

- 题名：Longitudinal review of portfolios with minimum variance approach before during and after the pandemic
- 作者：Genjis A. Ossa, Luis H. Restrepo
- 年份：2025
- 来源：[arXiv 2507.15111](https://arxiv.org/abs/2507.15111)

论文以 2024 年 1 月 17 日的成交量快照选出四只哥伦比亚本地股票，主要使用 Grupo Aval 金融门户的 2015–2023 年日行情。作者在涵盖疫情不同阶段的重叠区间内，使用样本协方差与 CAPM 预期收益绘制 Markowitz 有效前沿，求取最小方差权重，并用 ICOLCAP 与哥伦比亚国债 TES 2024 分析市场风险及超额收益。权重由各区间的完整数据反推，且资产选择的快照晚于研究行情。这种描述性设计无法直接用来评估前瞻持仓表现。[论文第 2–4 节](https://arxiv.org/pdf/2507.15111) · [Grupo Aval 金融门户](https://www.grupoaval.com/wps/portal/grupo-aval/aval/portal-financiero/renta-variable/acciones-bolsa-colombia/resumen-dia)

本实现保留简单日收益、协方差和最小方差配置，将论文的分阶段风险比较改为每月滚动计算。对截至信号日的最近 252 个美国交易日，按 ILF 日收益在同一窗口内的第 25 百分位划分压力日和其余交易日，分别估计样本协方差。目标权重非负且总和为一，最小化两种协方差下较大的组合方差。压力标签只用于回看窗口内的历史观察，下一持有期按同一组权重执行。求解使用 SciPy SLSQP，省略 CAPM 预期收益、切点组合和资本市场线。样本内用单矩阵最小方差比较状态划分的作用。

## 开源同类实现

- PyPortfolioOpt（MIT）的 `EfficientFrontier.min_volatility` 以单一协方差矩阵和预算约束构造全局最小方差问题，与论文的有效前沿共享方差目标。本实现参考其将方差目标与预期收益分离的方式，以两套状态矩阵的较大方差为目标，自行实现求解与成交模拟。[GitHub 源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- skfolio（BSD-3-Clause）的最小方差演示按时间前推风险估计，回测文档区分目标权重与漂移后权重，并以实际交易额计算换手。本实现参考这两点。样本长度、状态划分和成交滞后均固定，费用在开盘成交时一次扣除。[前推示例](https://skfolio.org/auto_examples/online_learning/plot_3_online_portfolio_optimization_evaluation.html) · [回测教程](https://skfolio.org/user_guide/backtesting_and_evaluation.html) · [PyPI](https://pypi.org/project/skfolio/)
- QuantConnect LEAN（Apache-2.0）的 `MinimumVariancePortfolioOptimizer` 用单矩阵、权重边界和目标收益约束求解。其约束设计可供比较，本实现只设非负权重和总权重约束，用开盘现金预算执行月度换仓。[GitHub 源码](https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/MinimumVariancePortfolioOptimizer.cs)
- 论文专用代码或复现包：none found。检索了 `"2507.15111" GitHub replication code notebook Ossa Restrepo`、`"2507.15111" "github.com" OR "zenodo.org" OR "osf.io" Ossa Restrepo` 和 `"Revisión longitudinal de portafolios" "código" "Ossa" github`，并检查了 arXiv 条目。以上项目均为方法参考，策略与成交代码独立编写。

## 数据与回测

- 免费公开数据来自 yfinance。组合使用哥伦比亚 ETF COLO（历史代码 GXG）、Bancolombia／Grupo Cibest 存托凭证 CIB、Ecopetrol 存托凭证 EC。ILF 只作拉美市场压力指标，BIL 只用于计算超额夏普。基准为同一资产池的月度等权组合，采用相同成交和费用规则。[COLO/GXG 基金说明](https://assets.globalxetfs.com/funds/documents/colo/Fact-Sheet_COLO.pdf) · [CIB 一比一换股公告](https://www.sec.gov/Archives/edgar/data/2058897/000119312525121701/d915929d8k12b.htm) · [EC 历史年报](https://www.sec.gov/Archives/edgar/data/1444406/000114420414024992/v375286_20f.htm) · [ILF 基金说明](https://www.ishares.com/us/products/239761/ishares-latin-america-40-etf)
- 回测区间为 2015–2025 年，2013-07-01 起下载预热行情。样本内为 2015–2019 年，样本外为 2020–2025 年。持仓连续跨过切分日。样本外允许用当时已收盘的行情更新协方差，超参数保持固定。样本外仍是历史前推模拟，研究设计参考了 2025 年论文。
- 每月首个交易日收盘后生成目标权重，下一美国交易日开盘按开盘价计算成交量。开盘前仍由原持仓承担隔夜波动。每笔买卖按成交金额收取 5 基点费用和 15 基点滑点，先预留两项支出再配置权重。使用分数份额，闲置现金不计息，期末按收盘价估值。
- 成交日按实际买卖金额绝对值之和除以成交前组合价值计算双边换手。输出 `turnover` 为日换手均值乘 252，`n_trades` 按有实质成交金额的单标的买或卖计数。夏普使用日收益均值及样本标准差并按 252 日年化，超额夏普先减同日 BIL 收盘总回报。回撤按每日收盘累计收益计算。

## 前视自检与风险

- 信号滞后与发布时点：当月首个交易日的收盘收益和压力观察标签只用当日及此前已完成的日行情。执行时只用下一交易日开盘价定量，当日收盘价用于估值。BIL 同日收益只在事后计算指标时使用。策略未使用宏观数据、财报或带发布延迟的因子。
- 拆股、分红和符号变更：开盘与收盘统一使用 yfinance `auto_adjust=True` 的总回报价格。以收益比值估计协方差，以相同标度的调整份额模拟开盘成交和收盘估值。未来拆股或分红产生的历史共同缩放因子在收益比值和成交金额中相消。采用复权所隐含的分红再投资，未单列分红应收日、税费和存托费用。GXG 改名为 COLO，CIB 一比一更换存托凭证并沿用代码，沿用 Yahoo 的连续行情。
- 资产池与幸存者偏差：样本开始前已有哥伦比亚 ETF 及银行、能源存托凭证三种暴露，按这三类建立固定研究篮子。原论文的 2024 年成交量排名没有进入选券。固定篮子仍有事后覆盖偏差，未重建当时全部上市及退市资产。ETF 与存托凭证可能持有同一公司风险，美元回报也包含哥伦比亚比索和汇率风险。
- 样本分离：所有敏感性和替代模型只执行到样本内截止日。默认规格单独按配置运行。状态条件协方差样本较少，相关性和压力机制可能变化；最小方差没有设定亏损上限。低流动性开盘、买卖价差和市场冲击可能使实际成交成本高于固定基点假设。
- 实测自检：截断样本外行情后，默认规格的样本内收益、换手和成交计数完全一致。改变首次成交日收盘价，开盘成交份额不变。分别缩放各标的历史复权价格，结果差异处于数值求解误差范围。全程开盘再平衡均有足够现金，计划成交日的公开日成交量均为正。
- `PARAM_COMBOS_TRIED: 7`。默认规格之外，分别考察 210／294 日回看、第 20／30 百分位、费用与滑点翻倍以及单一全窗口协方差。后六组只在样本内报告。

在本目录运行以下命令。行情缓存位于 `./data_cache/`，标准输出末行为 `RESULTS_JSON`。

```sh
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

正式运行的标准输出见[回测日志](logs/official_backtest.log)。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

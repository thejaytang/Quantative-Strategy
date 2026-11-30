# 748_ performance_evaluation_of_equal_weight_p

研究策略，待审阅。比较长期日收益估计得到的最大夏普组合、全局最小方差组合和等权组合。三者使用同一资产池、调仓时点和成交摩擦。默认策略是最大夏普组合，等权是基准，最小方差用于观察移除均值估计后的区别。

## 论文与实现

Performance Evaluation of Equal-Weight Portfolio and Optimum Risk Portfolio on Indian Stocks，Abhiraj Sen, Jaydip Sen，2023。[arXiv](https://arxiv.org/abs/2309.13696)

原文第 3–5 节用 Yahoo Finance 的日收盘价，在印度 NSE 的 13 个行业分别挑选自由流通市值靠前的十只股票。用 2017–2021 年数据估计收益和协方差，从 10,000 个随机权重组合中找最小方差和文中所称的最优风险组合，与等权组合比较。2022 年测试使用年初价格建仓、年末价格计值。原文部分成分名单标注为 2022 年 12 月底的排名，用于期初投资决策会引入成分前视。测试只有一个年度，文中对夏普比率及其 1% 输入的描述也不足以明确复现标准超额收益夏普。[论文全文](https://arxiv.org/pdf/2309.13696)

本实现以美国最早的九只 Select Sector SPDR ETF 跨行业配置，保留约五年的估计窗口、仅做多且权重和为一的约束，以及最长约一年的调仓间隔。每年使用最近 1,260 个交易日的日总收益算术均值和样本协方差，按 252 日年化。最大夏普目标使用年化预期收益减去滞后的 `^IRX` 年化收益率，再除以组合年化波动率。用 SciPy 求解与切点权重等价的凸二次问题。如果所有预期超额收益均非正，持有过去窗口估计夏普最高的单只 ETF。最小方差对照直接最小化组合方差，等权对照在同一时点恢复等权。美股行业 ETF 的结果仅针对这个跨行业实验。

## 开源同类实现

- PyPortfolioOpt（MIT）。阅读了 `max_sharpe` 和 `min_volatility`，采用切点问题的变量代换思路。本文独立用 SciPy SLSQP 实现求解，并加入年度历史窗口和开盘成交模拟。PyPI 示例中的静态权重演示仅用于理解接口。[源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py) · [许可证](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- QuantConnect LEAN（Apache-2.0）。阅读了均值方差组合构建模型中的滚动收益窗口和优化器输出目标权重的做法。其示例可按洞察驱动调仓，默认最小方差优化器带有目标收益输入。本实现采用固定年末信号、无目标收益约束的最小方差对照，以及同一套滞后开盘成交逻辑。[源码](https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/MeanVarianceOptimizationPortfolioConstructionModel.py) · [许可证](https://github.com/QuantConnect/Lean/blob/master/LICENSE)
- Quantopian Markowitz 教程。其 `cvxopt` 示例按一系列目标收益绘制有效前沿，本实现直接解全局最小方差和切点组合两个目标。教程仅作背景阅读。[Notebook 镜像](https://notebook.community/d00d/quantNotebooks/Notebooks/quantopian_research_public/presentations/LECTURE_Stanford_Quantopian_Tutorial_and_Markowitz_Optimization)
- 原论文配套代码 `none found`。在论文正文、arXiv 和网络搜索中查找，检索词包括 `2309.13696 GitHub Abhiraj Sen Jaydip Sen notebook replication`、`Performance Evaluation of Equal-Weight Portfolio Sen GitHub` 和 `2309.13696 Papers With Code`。代码为独立实现。

## 数据与成交

- 仅使用 `yfinance` 下载 Yahoo Finance 免费日线与公司行动。ETF 池为 XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY，固定为 2004 年报告已列明的完整发行系列。行业归类与基金成分随时间变化。现金收益参照为三个月美国国库券报价 `^IRX`，以报价百分数除以 100 得到年化近似值，再除以 252 用于日超额收益统计。缓存位于 `data_cache/`，脚本会打印源数据抓取时间。[2004 年基金报告](https://www.sec.gov/Archives/edgar/data/1064641/000095013504002995/b50474stnvcsr.txt) · [Yahoo Finance 的 `^IRX` 历史行情](https://finance.yahoo.com/quote/%5EIRX/history/)
- 行情请求从 1999 年 1 月 1 日开始，2006 年之前的数据用于滚动预热。IS 从 2006 年 1 月 3 日至 2015 年 12 月 31 日，OOS 从 2016 年 1 月 4 日至 2025 年 12 月 31 日。OOS 延续 IS 期末状态。各年的参数估计都只使用当时已经结束的历史窗口，样本切分和默认规则固定。
- 最后一个年度交易日收盘后生成权重，延迟一个交易日，在次年首个交易日开盘成交。旧仓承受前收至开盘的变化，成交数量由开盘价及可用资金决定，新仓承受开盘至收盘的变化。买卖双边每笔计 5 bps 费用和 5 bps 滑点。允许分数份额，先为实际买卖金额预留摩擦成本，剩余现金不计息。期末按收盘价计值。
- 使用 Yahoo Finance 已按拆分统一单位的开盘与收盘价。现金分派按公开除息日计入前一日已持有的仓位，并假设在除息日开盘再投资。总回报用相邻时点比率计算，拆分产生的共同单位缩放在比率中抵消。代码检查记录拆分附近是否仍存在未调整的价格跳变。

## 前视自检与稳健性

- 信号窗口止于年末收盘。开盘调仓依赖旧仓、前收、开盘价及已公告的除息事件，成交数量与当日收盘无关。ETF 收盘数据在收盘后用于信号，`^IRX` 对齐时仅沿用过去已知报价并再延迟一个交易日。公司行动用截至各估值日的除息事件，拆分单位统一处理。另做了成交日收盘和 `^IRX` 报价扰动、拆分单位统一缩放及 OOS 行情扰动检查。
- 脚本用截断至 IS 的行情独立计算默认路径，再逐日比较完整回测的 IS 前缀。稳健性仅用该截断样本运行，比较 1,134 和 1,386 日窗口以及费用提高至 15 bps 的情形，后者滑点仍为 5 bps。默认规格继续采用 1,260 日窗口与原费用。`PARAM_COMBOS_TRIED: 6` 包含默认、最小方差对照、等权基准和三项稳健性试验。
- 日收益年化为 252 个交易日。`sharpe` 以零收益为参照，`sharpe_excess` 以同一日的滞后 `^IRX` 日代理收益为参照。换手是买卖成交额之和除以开盘调仓前组合价值，再按日均值年化。`n_trades` 按成交金额超过开盘组合价值 `10^-10` 的 ETF 笔数计。`RESULTS_JSON` 的 `benchmark` 为等权全区间指标，分段指标也会打印。

## 风险

历史均值误差可使最大夏普权重集中，相关性与波动率在新环境中可能快速变化，年度调仓对突发事件反应较慢。选用样本前已公开的完整 ETF 系列，避免用当今存续个股重建历史成分，但结果仍受特定发行系列、行业定义变化和历史行情数据修订影响。分红按除息日再投资近似，忽略分红支付时差、税费、市场冲击、资金规模约束和实际成交偏差。

## 运行

在策略目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。脚本先输出 IS 稳健性，再报告默认策略和两种对照。最后一行以 `RESULTS_JSON: ` 开头。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

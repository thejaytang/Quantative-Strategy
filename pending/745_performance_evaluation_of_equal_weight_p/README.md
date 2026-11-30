# 745｜等权、最小方差与最大夏普组合

## 论文与思路

Abhiraj Sen, Jaydip Sen，2023。*Performance Evaluation of Equal-Weight Portfolio and Optimum Risk Portfolio on Indian Stocks*。[论文](https://arxiv.org/abs/2309.13696)

论文以印度 NSE 十三个行业的自由流通市值前十名为股票池，从 Yahoo Finance 获取日线。摘要对估计期的表述跨到了 2022 年，正文第 3 节明确用 2017–2021 年的 `Close` 估算收益与协方差，用 2022 年行情评估；第 4 节的行业成分依据 2022 年末排名，存在事后选股。作者在每组约一万个随机权重中寻找最小方差和最大夏普组合，另设等权组合，主要用单年期末收益比较等权与最大夏普。其中第 3.7 节对夏普及 1% 假设的文字说明不够明确，本文采用明确的超额收益除以波动率定义。论文的单年、跨行业结果难以支持长期外推。[全文第 3–5 节](https://arxiv.org/pdf/2309.13696)

本策略研究以美国大盘股票为代理，比较三种配权方式。每年用最近 1,260 个交易日的日总收益样本估计均值和协方差 `Σ`。官方组合最大化 `(wᵀμ − r) / √(wᵀΣw)`，`r` 为同一历史窗口内 BIL 日总收益的均值。最小方差组合最小化 `wᵀΣw`，等权基准给每只股票相同权重。三者均为仅做多且目标权重和为 1。最大夏普用变量替换得到凸二次问题，与最小方差均以 SciPy SLSQP 求解。若所有资产的估计超额收益均非正，则取单资产夏普最高者，在全投资约束下仍是最优解。用一个跨行业股票池、逐年滚动和独立的样本切分替代论文的逐行业单年比较，保留均值、协方差与等权的配权差异。

## 开源同类实现

用 `"2309.13696" github notebook replication Abhiraj Sen`、`"Performance Evaluation of Equal-Weight Portfolio and Optimum Risk Portfolio on Indian Stocks" GitHub paper code author`、`"2309.13696" "code" replication dataset notebook GitHub Quantopian Sen`、`PyPortfolioOpt max_sharpe min_volatility tutorial python PyPI Markowitz equal weight Quantopian notebook walk forward` 和 `QuantConnect LEAN mean variance portfolio construction minimum variance Sharpe` 检索论文代码、复现包、教程、量化平台示例和 Python 包。论文专属实现为 none found。

- **PyPortfolioOpt（MIT）**。阅读 `EfficientFrontier.min_volatility()` 和 `max_sharpe()`，参考方差目标和切点组合的凸变换。这两种求解都可替代论文的随机权重采样。这里用 SciPy 独立求解，显式用历史 BIL 估计日无风险收益，定义全非正超额收益的处理，并实现滚动与成交模拟。[求解源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py) · [教程](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/docs/UserGuide.rst) · [PyPI](https://pypi.org/project/pyportfolioopt/) · [许可证](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE)
- **QuantConnect LEAN（Apache 2.0）**。阅读组合构建模块，参考按观测时点维护收益窗口、将求解与调仓分开的设计。模块默认每日更新、允许多空，并向最小方差优化器传入目标收益。这里用无目标收益下限的全局最小方差，以及固定股票池、年度做多和次日开盘模拟。[组合构建源码](https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/MeanVarianceOptimizationPortfolioConstructionModel.py) · [许可证](https://github.com/QuantConnect/Lean/blob/master/LICENSE)
- **portfolio-data-analysis**。另检索到相近的印度股票示例。项目说明列出等权、最小方差和最大夏普，但以整段数据拟合静态权重。这里对三个组合采用一致的滚动执行和费用。只参阅说明，未引入代码、数据或结果。[项目](https://github.com/aam-007/portfolio-data-analysis)

上述来源用于方法比较，程序独立编写。

## 数据与样本

- 股票池采用 Fidelity VIP Index 500 Portfolio 披露的 2010-12-31 前十大股票，文件于 2011-02-25 提交，早于首个信号。固定为 XOM、AAPL、MSFT、GE、CVX、IBM、PG、T、JNJ、JPM。该跨行业代理池不覆盖全部行业。[基金报告](https://www.sec.gov/Archives/edgar/data/831016/000003534811000007/main.htm) · [申报日期](https://www.sec.gov/Archives/edgar/data/806180/000080618011000003/sym495.txt)
- 股票和短期国库券 ETF BIL 的美元日线及公司行动来自 Yahoo Finance，经 `yfinance` 免费获取，缓存于 `data_cache/`。运行会打印实际快照下载时间。[下载接口](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 行情自 2007-07-02 预热。样本内为 2013-01-02 至 2019-12-31，样本外为 2020-01-02 至 2025-12-31。按美国股票交易日历校验全量报价，含临时休市。样本切分时延续原有仓位和资金。样本外是事后定义的时间留出，策略研究于样本结束后进行。[NYSE 交易日历](https://www.nyse.com/trade/hours-calendars)

## 成交与计量

- 每年首个交易日收盘形成目标权重，默认于下一交易日开盘计算分数股等价数量并按该开盘价模拟成交。首个信号为 2013-01-02 收盘，首笔成交为 2013-01-03 开盘。买卖均收取 5 个基点费用和 5 个基点滑点。先按旧仓开盘价值和双边摩擦确定可投资金额，先卖后买，保留非负现金。现金收益按零计。
- `auto_adjust=False` 的开盘与收盘行情使用 Yahoo 已调整拆分的同一单位，现金分派以除息日开盘再投资方式计入总收益。旧仓隔夜因子为 `(当日开盘 + 当日每单位分派) / 上日收盘`，成交后持仓按 `当日收盘 / 当日开盘` 计价。现金分派在模型中是总收益再投资，实际发放日、成交价以及税费可能不同。非现金分拆采用 Yahoo 价格中反映的调整。
- 收益以组合实际持仓漂移和成交费用计算。年化换手为每日买卖名义金额之和除以成交前开盘组合价值，再按每年 252 个交易日年化。交易笔数按发生有效买卖的标的逐只累计，含初始建仓。报告零利率夏普及以 BIL 日总收益为参照的超额夏普，最大回撤包含各段起始价值。

## 前视自查与稳健性

- **信号滞后**。窗口右端是信号日收盘，排定的权重最早在下一交易日开盘执行。开盘定量只用旧仓、现金、当日开盘价及除息调整。成交日收盘价用于后续估值和当日收盘后的决策。
- **数据可用时点**。股票池来源在首个信号前公布。风险估计仅使用已结束交易日的股票和 BIL 日线，未使用财报、宏观数据或未来指数成分。除息调整在生效日使用，Yahoo 历史快照缺少逐次发布和修订记录。
- **拆分与复权**。使用同单位的行情与分派；历史拆分导致的每单位统一缩放在收益比值和开盘金额计算中抵消。未把拆分重复计入收益。
- **样本切分**。默认 1,260 日窗口根据论文五年估计期固定。稳健性只在样本内测试 1,134 日、1,386 日及默认窗口双倍费用和滑点。`PARAM_COMBOS_TRIED: 5` 含最大夏普和最小方差的固定规格，以及三个样本内变体；等权为对照组。官方结果始终使用默认最大夏普规格。

自查覆盖信号与成交的交易日间隔、成交日收盘价扰动、开盘资金及费用核对、拆分单位缩放及截去样本外行情后的样本内结果一致性。

## 偏差与风险

股票池使用测试前发表的完整名单，同时仍是研究时选择的单一历史截面。样本包含持续上市并有连续 Yahoo 报价的公司，结果不能代表含退市股的动态指数或上市公司总体。GE 等公司的业务及分拆前后敞口有别。均值误差可能使最大夏普组合集中于少数标的；协方差在市场状态切换后也可能失效。年度调仓可能反应迟缓，BIL 是带基金费用和市场波动的短债代理。固定费用和滑点及分数股模拟只近似实际成交，未建模市场冲击、盘口深度和税费。

已回测，待审查。在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。末行为 `RESULTS_JSON`。[官方运行日志](logs/official_run.log)


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

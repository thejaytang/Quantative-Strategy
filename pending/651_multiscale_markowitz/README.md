# 651_multiscale_markowitz

已回测，待审（新策略）。用于研究。

## 策略思路

同一组行业 ETF 的波动率与相关性会随持有期限变化。每月用最近 125 个交易日估计 1、5、21 日对数收益的协方差。每个尺度按起始偏移划分为多组，同组内的收益块互不重叠。先对各组样本协方差取平均，再除以该尺度的交易日数，最后对三个尺度等权平均。对所得矩阵求解只做多、权重和为一的最小方差组合。基准沿用同一资产池、窗口、成交和成本规则，仅使用 1 日尺度的协方差。

## 论文来源

**Multiscale Markowitz**，Revant Nayar、Raphael Douady，2024。[arXiv 摘要页](https://arxiv.org/abs/2411.13792) · [论文全文](https://arxiv.org/html/2411.13792v1)

论文第 3 节比较了多尺度风险约束、权重汇总和协方差汇总，实证采用协方差除以期限后取平均的方法。第 7 节描述的五年研究横跨 2019 至 2024 年，分别对 11 个美国行业 ETF 和 9 个 ETF 所代表的风格因子进行轮动研究，使用 125 日窗口，并比较最小方差、以简单移动平均估计预期收益的最大夏普，以及低频收益块的不同抽样方式。论文将交易成本视为可忽略，也未给出精确的聚合尺度、行情供应商或成交时点。

本实现只研究行业轮动，沿用论文的 125 日窗口、分相位估计和多尺度协方差最小化。1、5、21 日、月频开盘成交和摩擦参数是本地研究设定。各尺度样本协方差直接描述二阶风险的期限差异，多重分形谱、连续时间分数扩散模型和目标 Hurst 约束属于论文讨论的理论扩展。组合只依赖协方差，对预期收益估计的敏感性留在研究范围之外。

## 开源同类实现

未找到作者代码或同论文复现包。检索覆盖 arXiv 代码入口、GitHub、PyPI 和 QuantConnect／Quantopian 风格笔记，所用检索词包括 `"Multiscale Markowitz" "Nayar" "Douady" code GitHub replication 2411.13792`、`"Multiscale Markowitz" Nayar Douady code QuantConnect Quantopian PyPI notebook implementation` 和 `GitHub wavelet multiscale portfolio allocation covariance wavelet portfolio optimization Python Hurst exponent implementation`。以下链接为阅读和比较过的相关实现，策略与成交模拟均为独立实现。

- **PyPortfolioOpt（MIT）** 的 `sample_cov` 将单一频率的样本协方差年化，`min_volatility` 可只用协方差求解权重。本项目借鉴估计器和优化器的接口分工，使用按期限归一化的多尺度矩阵和 SciPy 求解。 [PyPI](https://pypi.org/project/pyportfolioopt/) · [风险估计源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py) · [优化源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py) · [许可证](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE)
- **OptimalPortfolios（MIT）** 的快速入门示例使用历史数据滚动估计月频 EWMA 协方差、按季度调整最小方差组合，并设置实施滞后和成本。本项目沿用逐时点滚动估计和信号滞后的设计，改用行业 ETF 日线、协方差跨尺度平均和开盘名义金额撮合。 [PyPI](https://pypi.org/project/optimalportfolios/) · [快速入门源码](https://github.com/ArturSepp/OptimalPortfolios/blob/main/examples/getting_started/production_quickstart.py) · [许可证](https://github.com/ArturSepp/OptimalPortfolios/blob/main/LICENSE.txt)
- **QuantConnect 社区的 Defensive Adaptive Asset Allocation** 展示了将多个期限的相关系数与单期限波动率结合的思路。论文和本实现直接组合各期限的完整协方差矩阵，资产配置也没有该示例中的动量筛选和仓位开关。仅参考其方法说明。 [社区笔记](https://www.quantconnect.com/forum/discussion/7330)

## 数据与样本

- 资产池为 11 只美国 SPDR 行业 ETF，名单见 `config.yaml`。数据为通过 yfinance 获取的免费 Yahoo Finance 日线和分配记录。BIL 仅作为事后超额夏普比率的短期国债收益代理，闲置现金按零利率计。
- 预热期从 2018-07-02 起，评价从 2019-01-02 起。样本内截至 2024-12-31，样本外为 2025-01-02 至 2025-11-28。分界后延续前期头寸和滚动窗口。用美股交易日历检查快照，纳入区间内两次临时休市。 [NYSE 交易日历](https://www.nyse.com/trade/hours-calendars) · [2025 年 1 月临时休市公告](https://ir.theice.com/press/news-details/2024/The-New-York-Stock-Exchange-Will-Close-Markets-on-January-9-to-Honor-the-Passing-of-Former-President-Jimmy-Carter-on-National-Day-of-Mourning/default.aspx)
- 本次运行遇到 Yahoo HTTP 429，使用同项目已保存的免费 Yahoo 日线快照，来源为相邻研究目录 `597_market_based_variance_of_market_portfoli/data_cache/daily_bars_e91aceece83090f5.csv.gz`。本目录的 `data_cache/` 保留回测所需字段与原始获取时间 2026-11-27T17:22:58+00:00，运行时只读取本地副本。缓存缺失时脚本通过 yfinance 直接下载。 [yfinance 日线接口](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html)
- 固定 ETF 池降低了对回溯成分股名单的依赖，但仍以现存产品为样本，遗漏已关闭或未入选基金，存在幸存者偏差。行业指数的分类和纳入规则也可能变化。

## 成交及前视自查

- **信号与滞后**。每月首个交易日收盘后，以截至该收盘的完整窗口计算权重。默认下一交易日开盘成交。成交数量按开盘价和开盘可用资金计算，当日收盘价仅用于收盘估值与其后的信号。
- **数据可用时间**。策略使用已结束交易日的收盘收益，无宏观数据或财报发布滞后。开盘只计入在除息日开盘生效、归属此前头寸的现金分配。BIL 的同期收益只进入事后指标。
- **拆股与复权**。行情采用 yfinance 的 `auto_adjust=False` 开盘和收盘，Yahoo 价格已按拆股统一份额基准。现金分配按除息日开盘再投资构造前向总回报，逐日开盘换算只用当日开盘、当日生效分配和上一日收盘。快照中的拆股事件列全为零。历史行情与分配仍可能由数据源更正。
- **摩擦和资金**。费用 2 bps 和滑点 3 bps 均按买卖绝对成交额计入。求解开盘后可投入金额，在买卖完成后保留足以覆盖摩擦的资金。初次建仓计入成本和换手，模拟允许分数份额。
- **样本分离**。官方规格预先固定，所有权重按当时已知数据滚动估计。敏感性测试只运行至样本内最后一个交易日，样本外数据不影响官方规格选定。

时序自查改变了成交日收盘价、样本外行情和单只 ETF 的拆股计价单位。对应的开盘数量、样本内每日结果和组合结果保持一致。另检查了除息日收益、计入买卖双边摩擦后的资金守恒及逐日现金非负。

## 试验与局限

`PARAM_COMBOS_TRIED: 6`，包括官方组合、一次单尺度基准和四种样本内预设变体。样本内变体分别将最长尺度改为 16 日和 26 日、将回溯窗口改为 110 日，以及将费用和滑点分别提高至 6 bps 和 9 bps。程序报告各变体和官方规格的结果。

同一尺度的不同相位共享部分日收益，较长尺度的有效样本量偏小，协方差与仓位对市场状态较敏感。最小方差可能集中于少数防御性行业，仍承担美国股票市场风险。开盘撮合以固定滑点和可即时撮合的分数份额为假设，无法反映开盘流动性、市场冲击、分配到帐时差、税费和整股限制。

收益和风险以 252 个交易日年化。超额夏普以逐日组合收益减 BIL 总回报后的序列计算。换手为买卖绝对成交额相对成交前资产价值的年度化合计，交易次数按实际发生的单只 ETF 买卖计数。

## 复现

在本目录运行以下命令。末行输出 `RESULTS_JSON`，其中 `benchmark` 为单尺度基准的全期指标，终端另打印其样本内和样本外指标。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

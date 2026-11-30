# 1041 · 状态转换下的欧拉尾部风险预算

研究用途 · 已回测 · 待 Gatekeeper 审查

## 论文与策略

**Some properties of Euler capital allocation**，Lars Holden，2024，arXiv 第 1 版，CC BY 4.0。[论文](https://arxiv.org/abs/2405.00606) · [全文](https://arxiv.org/pdf/2405.00606) · [许可](https://creativecommons.org/licenses/by/4.0/)

论文第 2、4 节从正齐次风险度量推导可加总的欧拉风险分配。在适当光滑条件下，预期损失（ES）的单项贡献是组合落入左尾时该项损失的条件均值。第 3、5 节用离散、相关及 Pareto 例子说明 VaR 贡献可能失去单调性，以及混用两种风险度量会造成资产与组合的 RORAC 评价冲突。第 6 节用两个标的、两年承诺期及资产续期的示例说明怎样按未来组合变化估计平均资本。第 7 节在 90 项由平移对数正态变量模拟的资产上比较普通蒙特卡洛、重要性抽样与 MCMC 对 99% VaR 贡献的估计。MCMC 需要先取得组合 VaR，并处理初始过渡及样本相关性。论文假定收益分布已知，例子均为理论或模拟，未提供历史市场样本、估计方法或 ETF 回测参数。[论文第 2–7 节](https://arxiv.org/pdf/2405.00606)

本研究将承诺期平均资本应用于五只跨资产 ETF 的月度配置。每个收盘用 SPY 最近 21 个日总回报的样本标准差及其最近 126 个观测的滚动中位数定义高波动和低波动状态。每个历史交易日的联合资产收益按前一个收盘已知的状态分组。用最近 252 个交易日估计两态转移矩阵，四种状态转移各加入一个伪计数。每个条件收益分布以 20 个伪观测的权重与同一窗口的总体分布混合。按信号状态和转移矩阵计算从成交日起未来 21 个交易日的期望状态占比，再加权两态各自的单日 95% ES。风险估计对承诺期内各日使用同一权重。回测中两次调仓之间的权重随价格变动。

在每个窗口内，用最差情景及分位边界的分数概率质量计算经验 ES，并用同一风险函数分配资本。对正敞口 `x` 最小化 `ES(x) − Σ bᵢ log(xᵢ)`，其中各 `bᵢ` 等于五分之一。以切平面求解，按风险函数的支持向量检查目标界与风险贡献，再将敞口归一化为全额做多权重。该方法在最终权重处直接求等风险预算，替代候选简述中的一次风险贡献倒数加权。状态转移、滚动窗口、配置参数及成交模拟均为本研究设定。

## 开源同类实现

检索论文题名和编号、作者代码、复现包、GitHub、PyPI、教程及 QuantConnect／Quantopian 风格笔记本。关键词包括 `"Some properties of Euler capital allocation" "Holden" official code replication GitHub notebook`、`expected shortfall CVaR risk parity portfolio risk budgeting QuantConnect Quantopian tutorial notebook GitHub Riskfolio skfolio PyPI`。论文的官方代码及复现包为 none found。以下实现用于比较，所有策略代码均独立编写。

- skfolio（BSD-3-Clause）。阅读 `RiskBudgeting.fit` 及 CVaR 教程，参考经验情景的凸风险预算、加权对数约束和按时间划分样本。这里用等价的对数惩罚、两态 ES 的承诺期加权和 SciPy 割平面，每月重估。[源代码](https://github.com/skfolio/skfolio/blob/main/src/skfolio/optimization/convex/_risk_budgeting.py) · [教程](https://skfolio.org/user_guide/optimization.html) · [PyPI](https://pypi.org/project/skfolio/) · [许可](https://github.com/skfolio/skfolio/blob/main/LICENSE)
- Riskfolio-Lib（BSD-3-Clause）。阅读 `rp_optimization` 的 CVaR 分支。该实现以 VaR 阈值和超阈值损失表达尾部期望，通过对数约束求风险预算。这里直接排序并截取概率尾部，核对分位边界的尾部质量，使用本地日线回测。[源代码](https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py) · [PyPI](https://pypi.org/project/riskfolio-lib/) · [许可](https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt)

## 数据、样本与执行

- 行情为 Yahoo Finance 的免费日线，经 yfinance 获取。风险资产是 SPY（美国大盘股）、TLT（长期美债）、GLD（黄金）、IEF（中期美债）、DBC（商品期货敞口）。BIL 的日总回报只用于超额夏普。原始返回表以 CSV 缓存在 `data_cache/`，首行保存 UTC 抓取时间。[Yahoo Finance](https://finance.yahoo.com/) · [yfinance，Apache-2.0](https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt)
- 行情覆盖 2008-01-02 至 2025-12-31，含预热。样本内为 2010-01-04 至 2019-12-31，样本外为 2020-01-02 至 2025-12-31。样本外延续样本内期末份额、现金和应收分派。
- 月末收盘计算信号，默认滞后一个交易日，次月首个交易日按当日开盘估值和换算零碎份额。每边成交额扣 5 bps 成本及 5 bps 滑点。按可动用现金和同轮净卖出所得确定可负担的买入量，现金无利息，余额保持非负。
- 使用 `auto_adjust=False` 的拆股调整开收盘价。信号和 BIL 总回报按 `(收盘价 + 当日每份分派) / 前收盘价 − 1` 计算，分派为股息和现金资本利得。开盘前持有的份额在除息日收盘确认应收，20 个交易日后转入可动用现金。
- 基准用同一组 ETF、调仓日、成交规则和成本做月度等权。以 252 个交易日年化，换手为双边成交金额占交易前开盘组合价值之比的日均值年化，笔数按产生实质成交的标的及日期计。

## 运行与稳健性

在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。程序输出抓取时间、价格调整口径、样本内稳健性、分期指标和基准，最后一行为 `RESULTS_JSON`。

`PARAM_COMBOS_TRIED: 7`。正式参数在运行前固定，样本内及样本外均产生模拟成交。六组稳健性变体逐项将窗口改为 210 或 294 日、将 ES 置信度改为 92.5% 或 97.5%、改用同一窗口不分状态的 ES，或将成本和滑点各提高至 10 bps。全部变体仅运行样本内，样本外使用正式配置。

## 前视自检

- 信号窗口截至成交日前第 `signal_lag_sessions` 个交易日收盘，历史收益按发生前已知的状态归组。开盘成交函数使用当日开盘价、滞后权重、现有份额与现金。成交日收盘价在成交后用于估值，并可进入后续信号。
- 信息仅来自日线和已到除息日的分派事件。状态、估计以及转移概率仅由当时可用的窗口生成。分派在除息日收盘确认，实际可用时间用统一延迟建模。BIL 只进入事后衡量。
- 拆股沿用 Yahoo 同一份额基准，比例收益和按开盘价换算的份额价值对统一缩放不变。信号未使用供应商事后向前复权的 `Adj Close`。
- 全部模型参数在正式运行前固定。稳健性输入在样本内期末截断。样本外允许滚动吸收在该时点已经发生的样本内或样本外历史数据。

自检扰动了样本外首日的收盘价和分派，开盘目标及成交量保持一致。截断样本外数据后，样本内路径保持一致。统一重缩放一只 ETF 的报价和每份分派只改变等值份额，回报及成交金额保持一致。另用人工情景检查了除息归属、延后结算和成交前后的现金约束。

## 已知缺陷与局限

- 无独立非作者审查
- ETF 资产池按现时可获得的长历史与存续状态回顾性选定，存在生存者和选择偏差。样本外分界为历史分段，整个样本也跨越论文发表前的时期。
- 日线与分派来自现时快照，供应商可能修订、回填或漏报。交易日使用可见的共同市场日线，无法独立排除全体标的同日缺失。
- 每个状态内的尾部情景有限，分布收缩及马尔可夫平稳转移假设可能低估新型共振和极端损失。SPY 波动率状态可能无法代表债券、黄金和商品的风险环境。两只美债 ETF 共享久期风险，等尾部预算未必带来等经济因子预算。
- 21 日承诺期风险量是对每日条件 ES 的平均，省略多日复合收益路径、再平衡内生效应和长周期流动性承诺。论文的已知分布、VaR 单调性例子、RORAC、资产续期及 MC／重要性抽样／MCMC 实验均未复现。
- 同一开盘价估值和成交、零碎份额、固定摩擦、卖出所得同轮可用、现金零利息及统一的分派支付延迟均是模拟假设。实际支付、成交及结算可能不同。DBC 含期货展期影响，价格和分派已体现基金层面费用，模拟省略投资者税费。

# 683 · 协方差不确定性下的最优组合配置

研究回测状态为 **已回测**，审查状态为 **待审查 / 新增**。在本目录运行下方命令。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 论文与策略

**Optimal portfolio allocation with uncertain covariance matrix**，Maxime Markov, Vladimir Markov，2023。[arXiv 原文](https://arxiv.org/abs/2311.07478)

原文以理论推导为主，分别考察 Wishart 协方差、分块移位 Gamma 方差和常态／压力双状态模型。附录 B 用模拟样本说明 Wishart 参数对波动率及相关系数的影响。附录 C 用 2008、2016、2020、2022 年的股票指数成分做月度波动率与相关性散点分析，成分取各年首日。本文回测使用第 4.2 节式（36）的目标函数与独立的 ETF 样本，附录 C 的数据和压力校准仅作为论文背景。[论文全文](https://arxiv.org/html/2311.07478)

每月以截至信号日的最近 252 个交易日简单总回报估计年化均值 $\mu$ 和样本协方差 $\Sigma$。正态均值误差矩阵 $D$ 的对角元素为 $252^2s_i^2/n$，其中 $s_i^2$ 为对应资产的日收益率样本方差，$n=252$。将样本估计代入论文第 4.2 节给出的解析边际化结果，再数值求解以下最大化问题。

$$
\mu^\top w - \frac{a}{2} w^\top D w
+ \frac{\alpha}{2a}\log\!\left(1-\frac{a^2}{\alpha}w^\top\Sigma w\right).
$$

风险惩罚随组合方差非线性增大。用 SciPy SLSQP 在对数的有限定义域内求解，约束 $w_i\geq 0$、$\sum_iw_i\leq 1$，剩余为零息美元现金。官方规格取附录 B 高不确定性示例的 $\alpha=10$，事先固定风险厌恶系数 $a=6$。ETF 选择、月度调仓、年化约定和均值误差尺度均为本实现的设定。回测模拟中扣减摩擦成本，优化目标保留式（36）的形式。

## 开源同类实现

- 作者附录 C 的公开 notebook 读取月度汇总数据、拟合 Huber 回归并绘制波动率与相关性图。用它核对附录 C 的实证范围。代码许可证未标注，本文独立实现式（36），使用 ETF 日线滚动估计。[作者 notebook](https://github.com/maxmarkov/portfolio-uncertain-covariance/blob/main/notebook-volatility-vs-correlation.ipynb) · [附录图表](https://github.com/maxmarkov/portfolio-uncertain-covariance/blob/main/notebook-volatility-vs-correlation-results.ipynb)
- Luxenberg 与 Boyd 的实现用 CVXPY 的 `log_sum_exp` 处理离散高斯混合的指数效用，与原文式（58）的双状态模型相近。参考其在对数空间求解受约束效用的思路。代码许可证未标注，本文使用 SciPy 和 Wishart 解析对数项独立编写。[论文代码](https://github.com/cvxgrp/exp_util_gm_portfolio_opt)
- `optimalportfolios` 的最小 ETF 回测示例有独立的滚动估计、权重实施滞后及按成交额收费。参考其回测设置，本文采用月末收盘信号、下一交易日开盘成交、逐笔买卖及现金约束。示例以周频 EWMA 协方差做季度最大分散化。项目许可证为 MIT，未复制源码。[ETF 示例](https://github.com/ArturSepp/OptimalPortfolios/blob/main/examples/backtests/minimal_backtest.py) · [PyPI](https://pypi.org/project/optimalportfolios/)
- 同时检索了 PyPortfolioOpt 的经典均值方差／协方差收缩、Riskfolio-Lib 的稳健优化、QuantConnect Lean 的均值方差优化器和 Quantopian 的协方差估计教程。以论文题名、`2311.07478`、`Wishart CARA portfolio` 配合 `replication`、`GitHub`、`QuantConnect`、`Quantopian`、`PyPI` 搜索，现成的式（36）逐期回测复刻为 `none found`。[PyPortfolioOpt](https://github.com/PyPortfolio/PyPortfolioOpt) · [Riskfolio-Lib](https://pypi.org/project/riskfolio-lib/) · [Lean](https://github.com/QuantConnect/Lean/blob/master/Algorithm.Framework/Portfolio/UnconstrainedMeanVariancePortfolioOptimizer.py) · [Quantopian 教程](https://notebook.community/quantopian/research_public/notebooks/lectures/Estimating_Covariance_Matrices/notebook)

## 数据、样本与成交

- yfinance 免费日线取 SPY（美股大盘）、IWM（美股小盘）、EFA（发达市场除美国及加拿大）、TLT（长期美国国债）及 GLD（黄金）。BIL 总回报仅作超额 Sharpe 的短期国库券代理。等权基准用同一资产池、调仓日和摩擦假设。行情缓存位于 `data_cache/`，`DATA_FETCHED_AT` 标示该快照的抓取时间。[yfinance](https://github.com/ranaroussi/yfinance)
- 行情从 2007-06-01 开始用于预热。回测为 2009-01-02 至 2026-10-30。样本内截止 2023-12-31（含），样本外从 2024-01-01 起，以实际开市日计，沿用跨界前的仓位与滚动历史。
- 每月最后一个交易日收盘后计算目标权重，按 `signal_lag_sessions: 1` 在下一交易日开盘执行。用开盘价及开盘时可用资金计算小数份额。先卖后买，资金不足时按比例缩减买入。单边佣金 2 bps，买卖价各加减 3 bps 滑点，佣金按含滑点价格计算。每日收盘估值。
- 采用 `auto_adjust=False` 的拆股调整 OHLC。信号用 $(C_t+d_t)/C_{t-1}-1$，其中 $d_t$ 是除息日每单位现金分配（含资本利得分配）。回测只给前一收盘已持有的份额计入应收分配，到除息后 30 个自然日或之后首个开市日转为可用现金。这是付款时间缺失时的固定近似。[Yahoo Finance 复权说明](https://help.yahoo.com/kb/SLN28256.html)
- `turnover` 为按开盘可用组合价值归一化的买卖总金额，再按交易日年化。`n_trades` 按实际模拟发生的单标的买卖计数。`sharpe_excess` 对组合与 BIL 的同日收益差做年化。

## 稳健性与前视自检

`PARAM_COMBOS_TRIED: 7`，包括官方配置和六个样本内试验。单独改变 $\alpha$ 至 8、12，以及 $a$ 至 5、7；比较保留均值误差项的均值方差极限；另将单边佣金和滑点分别提高到 5 bps。等权基准为固定参照。稳健性输出仅取样本内，官方 `RESULTS_JSON` 使用预先固定的配置。

- **信号滞后**。逐个检查信号与成交对应的交易日差。扰动首个样本外成交日的收盘价，目标权重、成交额和笔数保持一致，当日估值随收盘价变化。
- **数据可得性及发布滞后**。信号只读取截至当日收盘的行情和当日及更早除息的分配，BIL 只进入事后计算的指标。用小样本测试分配归属与现金释放时间，完整回测逐日检查现金及份额非负。
- **拆股及调整**。对 SPY 的开盘、收盘与现金分配同时换算拆股单位，信号和组合逐日结果一致。这三个序列的共同缩放在收益率、成交额和估值中抵消。
- **样本内外隔离**。将数据截到样本内末日单独运行，再扰动拆分线后的价格和分配重跑，两次样本内逐日结果均与官方路径一致。各月重新估计历史窗口，跨界后沿用同一配置。

## 风险与限制

固定 ETF 池依据目前可获取的存续基金选取，存在幸存者偏差和事后选池偏差。三个股票 ETF 的风险敞口有重叠，黄金与长债在不同宏观阶段的对冲效果会变。日均值、协方差和独立正态均值误差的估计对极端行情与结构变化敏感，Wishart 分布及固定自由度对胖尾和压力情形的描述有限。Yahoo 历史快照可能修订，现金分配的实际支付时间可能偏离模拟，开盘成交与固定滑点也简化了流动性、市场冲击和税务影响。样本外结果来自一次固定的历史切分。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

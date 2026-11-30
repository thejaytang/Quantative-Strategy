# 691_ f_betas_and_portfolio_optimization_with

研究状态为已回测，待 Gatekeeper 审查。

## 论文与策略

Rui Ding（2023），*f-Betas and Portfolio Optimization with f-Divergence induced Risk Measures*。[arXiv 原文](https://arxiv.org/abs/2302.00452)

论文用平方 Hellinger 距离定义概率扰动集合，将历史情景重新加权，使市场的加权损失最大。在这组压力概率下，资产的加权损失除以市场的加权损失即为 f-Beta。第 6 节取标普 500 指数为市场组合，以道指成分股展示 2006-01-01 至 2013-06-28、2013-07-01 至 2021-01-01 的两段历史，并比较 2006 年、2013 年不同半径下的偏差 Beta。第 7 节还用 2013 年、2022 年展示回撤 Beta 的半径敏感性。论文的案例数据来自 Yahoo Finance；实证部分展示了风险暴露的差异和跨期变化，配置规则及滚动交易是本研究的扩展。[论文第 5–8 节](https://arxiv.org/html/2302.00452#S5)

1. 以最近 252 个交易日的简单总收益为等概率情景，固定平方 Hellinger 半径 `0.20`。以 SPY 为市场代理，分别对均值减当日收益的偏差、非复利累计收益的回撤求最坏概率。每种压力概率应用于全部行业，各行业的压力损失除以同口径的 SPY 压力损失。偏差使用论文式（25）。
2. 回撤使用论文式（26）–（29）的市场共同峰值。从窗口起点的零累计收益开始，并取最新的并列峰值。按式（27）的累计收益差定义，从市场峰值收盘计算至当日收盘，排除峰值日自身的收益，使 SPY 代入行业公式时的 Beta 等于 1。
3. 用线性规划最小化组合在两个归一化压力暴露中的较大值。组合仅做多、目标满仓、单行业目标权重上限为 20%。两组最坏概率由 SPY 独立估计，并在配权时固定。有限历史情景上的概率问题用一维求根精确求解。本研究采用单路径、固定市场代理和受限组合；论文的多路径有效前沿及 CAPM 最优性推导属于原研究。

## 开源同类实现

- Iyengar Lab 的 E2E-DRO（Apache-2.0）用 Hellinger 概率集合构造凸优化层，对预测残差的风险做稳健配置，并允许学习半径。它提供了对照，说明同一种散度可用于不同风险目标。本实现按 Ding 的距离归一化，对两组 SPY 损失求最坏概率，再在固定概率下求组合权重。半径预先固定，代码独立编写。[项目](https://github.com/Iyengar-Lab/E2E-DRO) · [Hellinger 优化层](https://github.com/Iyengar-Lab/E2E-DRO/blob/main/e2edro/e2edro.py)
- skfolio（BSD-3-Clause）的教程展示了围绕历史经验分布调节稳健半径和按时序切分。回测指南说明了调仓间的权重漂移，也区分成交日一次性扣费和按持有期摊费。本实现采用这些评估思路，以平方 Hellinger 距离替代 Wasserstein CVaR，并按开盘成交额即日扣费。代码独立编写。[PyPI](https://pypi.org/project/skfolio/) · [稳健 CVaR 教程](https://skfolio.org/auto_examples/distributionally_robust_cvar/plot_1_distributionally_robust_cvar.html) · [回测指南](https://skfolio.org/user_guide/backtesting_and_evaluation.html)
- 论文直接复现包 `none found`。检索覆盖论文页面、GitHub、QuantConnect、Quantopian 和 PyPI，使用 `2302.00452 replication code`、`Rui Ding Hellinger-Beta Hellinger-Drawdown Python`、`Hellinger divergence portfolio optimization` 及对应站点限定词。

## 数据、区间和成交

- 价格取 yfinance 免费日线，下载缓存位于 `data_cache/`。配置中的九只 Select Sector SPDR 行业 ETF 均于 1998 年成立。采用预先存在的完整创始系列，分散个股风险，也避开用今天的指数成分股回填历史。实验仍局限于一个基金系列，承担系列选择、指数行业重分类和基金结构变化造成的历史可比性风险。[基金成立日期](https://www.ssga.com/library-content/products/fund-docs/etfs/apac/jp/spdr-product-list-japan.pdf)
- 行情从 2007-07-02 开始预热。样本内为 2009-01-02 至 2023-05-31，样本外为 2023-06-01 至 2025-12-31，覆盖论文预印本最后一次修订后的交易日。两个区间共享连续净值路径，样本外的第一天继承样本内收盘仓位。基准为第一日开盘买入后持有的 SPY，入场费用与策略相同。超额 Sharpe 以 BIL 日总收益为现金代理，首日两者都从开盘起算。
- 默认每月首个交易日开盘调仓，信号截止上一交易日收盘。按开盘标记现有头寸，先计卖出所得，再据开盘价和可用现金确定买入等价份额。每边按实际成交名义额分别扣 5 个基点费用、5 个基点滑点。日内收益按开盘成交后的头寸到收盘计入，调仓间随价格自然漂移，余留现金零利率且非负。部分份额用总收益等价单位模拟。
- yfinance `auto_adjust=True` 对开盘和收盘采用一致的总收益复权基准，拆分及现金分配反映在价格比率中。收益用收盘对前收盘，开盘成交估值用开盘对前收盘，日内估值用收盘对同日开盘。单标的未来复权共同倍数在这些比率中抵消。历史源数据仍可能修订，复权等价模型也省略了股息发放日现金安排。
- 报告中的换手率为买与卖两侧名义额之和占当日成交前组合市值的比例，按区间年化。成交次数为发生的标的级买卖笔数。CAGR、波动率和两种 Sharpe 按每年 252 个交易日计算，最大回撤使用区间累计净值并计入初始净值。

## 稳健性与前视自检

- `PARAM_COMBOS_TRIED: 6`。主规格一组；样本内单独测试半径 `0.15` 与 `0.25`、窗口 `210` 与 `294` 个交易日、费用及滑点各上调至 `10` 个基点。参数逐个变化，主规格预先锁定，测试不参与挑选。命令输出 `ROBUSTNESS (IS ONLY)` 和主规格结果。
- 信号滞后与成交量。信号窗口上界是调仓前一交易日收盘，仓位估值与份额计算止于成交日开盘，成交日收盘只用于之后的估值与信号。
- 数据可用性。信号只用当时已收盘的交易所价格，无财报、宏观发布数据或修订值输入。BIL 只在事后评价超额收益时使用。
- 拆分与分配。开盘、收盘用相同复权序列，计算只依赖标的自身的跨时点比率，不使用复权绝对价格做筛选或配权。
- 样本分隔。稳健性计算只接收样本内行情和预热历史，样本外仅执行冻结的主规格，月度滚动估计始终只读取当时可见的历史。
- 对照测试改动了成交日收盘价及样本外价格，确认相应开盘下单输入和样本内结果一致。分标的缩放整个价格历史后，权重与每日结果在数值误差内一致。另核对了 XLF 的 2016 年特别分配和创始系列中部分基金的 2025 年拆分日复权序列。[XLF 分配](https://www.ssga.com/library-content/products/fund-docs/etfs/us/tax-documents/US-Form-8937-XLF-Signed-New.pdf) · [XLE 拆分](https://www.ssga.com/library-content/products/fund-docs/etfs/us/tax-documents/us-tax-form-state-street-energy-select-sector-spdr-etf-2025.pdf)

## 风险与运行

压力分布只能重排历史情景，少数极端交易日可能主导概率。论文也观察到不同年份的资产 Beta 对应力变化方向不一致。行业约束下，最小化两类市场暴露仍可能留下单一主题、估值和利率风险，强势市场中也可能落后于 SPY。回测采用固定滑点及可分割份额，实际开盘流动性、冲击和费用可能不同。

在本目录运行以下命令。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

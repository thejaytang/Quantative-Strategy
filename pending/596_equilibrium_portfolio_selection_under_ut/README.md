# 596 · 跨资产对数收益效用与方差配置

研究用途。代码以月度 ETF 配置检验论文的目标函数，审查状态为待复核。

## 论文与模型

Equilibrium Portfolio Selection under Utility-Variance Analysis of Log Returns in Incomplete Markets  
Yue Cao, Zongxia Liang, Sheng Wang, Xiang Yu · 2025 · [arXiv:2511.05861](https://arxiv.org/abs/2511.05861)

论文第 2–5 节用条件指数效用与终点对数收益方差定义目标，以局部偏离刻画开环均衡。市场含一个风险资产、无风险资产和一个不可完全对冲的随机因子。零相关或有界约束下可建立均衡存在性，一般非零相关情形的近似误差为 `O(ρ²)`，依赖小相关系数与额外正则性。第 6 节以截断 Ornstein–Uhlenbeck 因子和 Euler 离散生成两年路径，用各时间步的前馈网络与终端残差训练三类 BSDE 模型。敏感性图基于模拟轨迹，论文未提供真实市场样本或历史交易检验。[论文全文第 6 节](https://arxiv.org/html/2511.05861v2#S6)

保留论文的指数效用 `U(x) = (1 − exp(−ζx))/ζ`（只平移常数）、终点累计对数收益的方差罚项 `γ Var(x)/2`，以及未来决策者独立重优化的思路。`ζ = 1` 和 `γ = 0.1` 沿用论文第 6 节基准设定。用 SPY 与 IEF 各自相对 BIL 的过去 63 个交易日总回报符号定义三种状态（均弱、分化、均强）。每月用已结束的最近 72 个开盘到开盘区间，按起始状态估计联合 ETF 回报与后续状态的经验分布。以 24 个等效观测向全窗口分布收缩，缓解样本稀疏。

先为第二期各状态求一月最优配置，再在固定这些后续决策的条件下选择第一期权重。第一期用条件指数矩与全方差公式衡量两期总回报，保留第一期回报和下一状态的关联。各期假设权重配置后自然漂移，风险资产权重介于 0 和 45%，BIL 介于 0 和 100%，权重之和为 1。仅执行第一期权重，下次调仓滚动重算。这是有限状态、两期、数值求解的近似，连续时间 BSDE、论文两年期限、神经网络及其均衡保证均未移植。费用由模拟成交扣除，目标函数使用费前情景回报。

## 「开源同类实现」

- 论文专属代码与复现包：none found。查阅 arXiv 正文与作者研究页，并用完整论文标题及 `2511.05861 Cao Liang Wang Yu github replication notebook PyPI`、`Equilibrium Portfolio Selection under Utility-Variance Analysis Quantopian Deep BSDE` 检索；未找到公开的论文专属代码。[arXiv](https://arxiv.org/abs/2511.05861) · [Xiang Yu 的研究页](https://sites.google.com/site/xiangyuama/research)
- DeepBSDE（MIT）。读了 `solver.py` 的分步网络、前向传播和终端损失，对照论文第 6 节。此处用经验转移和向后求解的两期优化，省略 BSDE 网络训练。[DeepBSDE](https://github.com/frankhan91/DeepBSDE)
- PyPortfolioOpt（MIT）。读了二次效用目标的源码与 PyPI 文档，参考权重约束和效用最大化的组织方式。此处以 SciPy SLSQP 优化组合财富的情景对数回报，使用条件指数效用和两期方差。[PyPortfolioOpt](https://github.com/PyPortfolio/PyPortfolioOpt) · [目标函数源码](https://raw.githubusercontent.com/robertmartin8/PyPortfolioOpt/main/pypfopt/objective_functions.py) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- ETF Portfolio Optimization with Walk-Forward Backtesting（MIT）。读了公开 notebook 的滚动估计、权重漂移和费用处理。参考滚动估计与买卖金额计费的思路；此处用下一交易日开盘重新计量现有头寸并联立求解费用与目标金额，约束现金，基准也扣入场费用。[项目](https://github.com/Kali-Uga/etf-portfolio-optimization) · [notebook](https://github.com/Kali-Uga/etf-portfolio-optimization/blob/main/notebooks/01_etf_portfolio_optimization.ipynb)

全部实现独立编写。

## 数据、成交与前视自检

- 使用 `yfinance` 的 SPY、VEA、IEF、GLD、VNQ、BIL 日频行情，缓存于 `data_cache/`。样本为 2014-01-01 至 2026-10-30 区间的交易日，预热数据自 2007-08-01 起。IS 截至 2019-12-31，OOS 自 2020-01-01 起。基准 SPY 与策略首次同日开盘入场后持有，超额夏普以 BIL 日总回报为基准。
- **信号滞后**。每月第一个交易日收盘计算信号，默认滞后一个交易日，于下一开盘按开盘价和当时市值换算分数单位。当日收盘只用于计价以及未来信号。每笔买入与卖出名义额各扣 3 bps 费用及 2 bps 滑点。成交金额与费用从同一个开盘预算支付，现金余额保持非负；期末自然计价。
- **数据可得性**。状态由当时已收盘的 ETF 行情构造；未使用宏观发布数据，也就没有宏观发布和修订时滞。训练情景须等到末端开盘已发生才进入历史窗口。BIL 当日收益仅用于事后计算超额夏普。
- **拆分与分红**。`auto_adjust=True` 对开盘与收盘应用相同的拆分、分红调整基准。信号与情景只用同一品种的价格比值，未来乘性调整会相消。模拟用复权分数单位，不重复加分红；现实分红现金时点、零股限制及行情供应商历史修订会使实际路径不同。
- **IS/OOS**。参数在查看 OOS 前固定；每期只滚动更新已发生情景，OOS 继承前期头寸。脚本重新对比 IS 截断数据和完整数据算出的 IS 信号权重。该时间切分是回溯检验，论文发表前的历史区段属于事后研究。

## 稳健性与风险

`PARAM_COMBOS_TRIED: 7` 包括默认规格、分别改变 `ζ` 为 0.75 和 1.25、分别改变 `γ` 为 0.05 和 0.15、同目标的一期模型、费用与滑点各提高到 10 bps。六个变体只运行 IS，完整区间使用默认规格。

ETF 池以当前仍存续且有长历史的品种固定，带来存续与事后纳入偏差。其他风险包括三状态划分粗糙、罕见行情样本不足、状态内条件分布漂移、开盘价理想化、费用模型未刻画市场冲击。收益为美元口径，未扣税。

在本目录执行：

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

换手率为逐日双向成交名义额除以相应成交前开盘市值，再以 252 日年化。交易次数按非零的单标的成交计数。末行 `RESULTS_JSON` 给出默认策略分段指标及全区间基准指标，输出另列 SPY 的 IS 和 OOS 指标。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

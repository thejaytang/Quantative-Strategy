# 976_ risk_aware_trading_portfolio_optimizatio

研究状态为已回测、待审。策略以 SPY 为底仓，在每月首个交易日收盘后，用历史损益情景评估由国际股票、美国国债、黄金、商品和房地产 ETF 构成的叠加组合。

## 论文与策略

*Risk-aware Trading Portfolio Optimization*，Marco Bianchetti, Gabriele D'Acunto, Gianmarco De Francisci Morales, Yuko Kuroki, Marco Scaringi, Fabio Vitale，2025，CC BY 4.0。[arXiv 原文](https://arxiv.org/abs/2503.04662)

论文第 3 至 5 节在给定底仓上搜索满足约束的叠加交易，用历史情景损益的均值、1% 分位点和交易成本构造比值目标。两项实验针对同一 2018 年 9 月 28 日银行组合截面，覆盖六种货币、127 个工具和 250 个风险情景。作者用 RATS 粒子群搜索离散工具及名义金额，并在小规模实验中用穷举核对最优值。期权情景须重估，并受 Delta、Vega、Gamma 约束。公开附录给出了候选工具和名义金额范围，未提供逐笔底仓及完整情景矩阵。

本实现每期从 100% SPY 的参考底仓出发，按 5 个百分点的网格搜索可由减持 SPY 融资的叠加权重，叠加合计上限为 40%、单品种上限为 20%。因子为 SPY 和 IEF 相对 BIL 的收益，在同一滚动窗口内用带截距的多元线性回归估计各资产的因子载荷。候选组合相对参考底仓的两个因子 β 变化绝对值分别限于 0.50 和 0.65，估计历史 VaR 也不得高于参考底仓。

对每组候选权重，用最近 250 个交易日的日收益构造等权历史损益情景。日均超额收益先扣除由收盘权重差估算并摊销到 21 个交易日的费率和滑点，再除以历史 1% 分位损失与日均成本之和。如果所有候选组合扣费后的历史平均超额收益均非正，则选成本调整后分位损失最小的组合。本实现保留论文的收益与尾部风险比值，用等权次序统计量替代论文式（11）的分位秩，以穷举替代粒子群，用 ETF 因子载荷近似敞口管理。

## 开源同类实现

原论文 RATS 代码和复现包为 none found。检索使用 `"Risk-aware Trading Portfolio Optimization" GitHub code 2503.04662`、`"Risk-Aware Trading Swarm" RATS GitHub PyPI replication`、`mean CVaR portfolio optimization transaction costs PyPI QuantConnect Quantopian notebook`，并查看 arXiv 页面及附录。

- PyPortfolioOpt `EfficientCVaR`，MIT。参考其用同一情景收益矩阵评估多个资产组合的做法。这里计算历史 VaR 分位损失并对底仓叠加权重穷举。实现独立编写。[实现](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_cvar.py) · [许可证](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/LICENSE)
- Cvxportfolio `TransactionCost`，GPL-3.0-or-later。参考其对买卖名义金额取绝对值估算比例费用，以及在决策和模拟中分别应用费用的建模思路。这里用固定费率和滑点，在开盘以现金约束求成交规模，省略成交量驱动的冲击项。实现独立编写。[实现](https://github.com/cvxgrp/cvxportfolio/blob/master/cvxportfolio/costs.py) · [许可证](https://github.com/cvxgrp/cvxportfolio/blob/master/LICENSE)

## 数据、成交与回测

- 数据来自 Yahoo Finance，经 yfinance 获取。底仓为 SPY，叠加池为 EFA、IEF、TLT、GLD、DBC、VNQ，BIL 用于历史超额收益和当日超额 Sharpe。冷启动下载并缓存 yfinance 原表的 CSV 序列化结果，首行记录 UTC 获取时间。缓存位于 `data_cache/`，复跑优先使用该快照。
- 历史窗口预热从 2008 年 1 月开始。回测为 2010 年 1 月至 2025 年 12 月，IS 截至 2019 年 12 月 31 日，OOS 自 2020 年首个交易日起。IS 和 OOS 沿同一连续资金路径计算，OOS 每期继续用当时已收盘的滚动窗口估计。
- 首日开盘建立 SPY 底仓。此后每月首个交易日收盘生成目标，默认延迟 1 个交易日，在下一交易日的开盘价成交。开盘按当时价格和可用现金确定成交量。买入和卖出均按成交名义金额扣除 2 bps 手续成本及 3 bps 滑点。模拟用同次开盘的卖出金额融资，求解可承担的目标价值，现金余额始终非负。
- 报价使用 `yfinance auto_adjust=False` 提供的拆股归一化 Open 和 Close。日情景收益用当日收盘与当日分配额之和除以上日收盘计算。旧仓在除息日收盘计入应收分配款，经过 30 个自然日后在首个交易日开盘转入可用现金。日末用收盘价标记剩余头寸。BIL 使用含分配的日收益，回测首日采用 BIL 开盘至收盘收益。
- 基准为同成本、同现金规则的 SPY 单资产组合，在同一月度开盘时点再投入已到账分配款。换手为期间买卖名义金额之和相对于成交前可用组合价值的日比例之和。每个有实质买卖的标的计一笔。年化使用每年 252 个交易日。

在本目录执行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。末行 `RESULTS_JSON` 报告默认规格的 IS、OOS、全期和 SPY 全期基准，期间基准另行打印。

## 稳健性与前视自查

`PARAM_COMBOS_TRIED: 5`。包含一个正式规格和四个 IS 检查。两个窗口敏感性规格分别将 250 日改为 210 日和 290 日，一个规格将 VaR 尾部概率改为 2%，一个规格将手续费和滑点提高至 10 bps 和 15 bps。各检查只改变所列参数、仅接收截至 IS 边界的数据，正式规格保持配置默认值。SPY 基准无策略参数搜索。

- 信号滞后。计算窗口包含信号日收盘，目标最早在下一交易日开盘成交。填单数量仅由开盘价、既有头寸、已结算现金和信号目标确定。
- 数据可用时间。模型只使用收盘后可见的历史日线和已过除息日的分配记录。收益计算纳入当日分配前，模拟已完成该日开盘成交。无宏观发布或财报数据输入。
- 拆股与复权。价格和分配额采用 Yahoo 历史拆股归一化单位。组合决策基于收益比及美元权重，证券各自的共同价格尺度在计算中抵消。开盘定量无需当日收盘或 `Adj Close`。
- IS/OOS。默认参数和时间边界在运行前设定。稳健性规格在 IS 截断后执行，OOS 只计算已定规格。窗口回看只向过去滚动，跨越分割点的窗口保留当时已知历史。

## 已知缺陷与局限

- 无独立非作者审查
- ETF 池在研究时回溯设定，包含存续基金，存在存活偏差和资产池选择偏差。固定的 OOS 切分属于历史检验，缺少独立前瞻样本。
- 原论文为静态银行组合的情景优化。本研究使用跨资产 ETF 的滚动日线，省略银行底仓、逐笔多币种衍生品估值、隐含波动率冲击、希腊字母约束、RATS 粒子群以及监管资本计算。结果只解释所实现的 ETF 组合。
- 250 日内 1% VaR 由少数极端情景决定，对资产相关性变化、历史窗口边界和异常报价敏感。VaR 不描述分位线外的损失大小。均值及回归载荷的估计会随市场状态变化，敞口约束和估计 VaR 约束仅作用于信号目标，实际权重会随价格漂移。
- 模拟假定开盘可按日线报价同时成交，可用同次卖出资金并允许小数头寸。固定费率和滑点未建模成交量冲击、拍卖流动性、部分成交、实际结算或税费。分配款入账日期用固定延迟近似，闲置现金无利息，BIL 是有费用和价格波动的现金收益代理。
- Yahoo Finance 的历史日线、拆股及分配记录可能修订，缺少历史数据版本以及逐条可用时间戳。下载快照固定了复跑输入，保留了供应商数据误差及历史修订风险。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

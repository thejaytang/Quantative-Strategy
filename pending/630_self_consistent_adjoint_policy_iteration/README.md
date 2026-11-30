# 630_self_consistent_adjoint_policy_iteration

研究候选 C219。已回测，待审。

## 思路与论文

Self-Consistent Adjoint Policy Iteration for Constrained Dynamic Portfolio Choice — Jeonggyu Huh, Yeoneung Kim, Seungwon Jeong，2026。[论文](https://arxiv.org/abs/2608.17808)

论文面向连续时间、有可预测收益和凸约束的动态配置。每轮用更新后的策略生成续期路径，冻结路径上的控制量，通过开环反向传播估计续期价值的梯度，再解带约束的 CRRA 二次 Hamiltonian。基础 Merton 设计给出策略无关的对照。主要数值实验包含单因子和三因子、50 资产的合成扩散模型，以已知或数值求解的 HJB 策略为参照，没有真实 ETF 样本期。论文报告的总体收敛结论依赖 CRRA 子类与方向改进、驻点相容等条件，有限样本审计覆盖指定状态和种子，在尾部状态下重新评估也可能输给固定初始策略的汇总估计。[论文第 2、4–6 节与附录 C](https://arxiv.org/html/2608.17808v3)

本策略在每月的信号日用最近 120 个交易日的历史，以带岭惩罚的联合线性模型估计未来 21 个交易日的 ETF 相对 BIL 对数收益与因子转移。训练配对的两个端点都已收盘。模型将同一历史配对中的收益残差和因子残差共同抽样，以保留二者的相关性。用相对 BIL 的财富定义 CRRA 效用，风险厌恶系数取论文合成主实验的 3。

从只考虑单期收益和风险的纯多头策略开始，在历史状态锚点上模拟两个 21 交易日的续期区间。每条路径固定已生成的权重并对初始因子求导，以 CRRA 幂次给路径梯度加权，再用岭回归拟合续期梯度。以 0.5 的步长更新梯度场后，使用更新后的反馈权重重新模拟。最终将收益与因子冲击的交叉协方差乘以续期梯度，把这一对冲项加入单期收益预测，然后解预算受约束的二次规划。所有 ETF 权重非负，风险 ETF 以外的预算投入 BIL，无杠杆。

本实现的工程简化包括离散月度决策、固定两轮更新、经验残差模拟和线性梯度场。模型在每个信号日重新拟合，部署时按月持有。论文的连续时间 HJB 基准、网格误差校正、总体占用测度审计与收敛证明超出本回测的适用范围。

## 开源同类实现

- 论文作者的公开复现包。阅读了数据说明、三因子主实验说明与 `simulate_tilted_targets`。借鉴了固定控制求导、按当前策略重估、先拟合梯度再求约束权重的研究结构。本实现用 ETF 残差构造离散路径，采用长仓预算约束。作者的许可声明未授予开源复用许可，源码仅作阅读参考。[作者复现包](https://github.com/huhjeonggyu/self-consistent-adjoint-policy-iteration)
- Cvxportfolio 的多期优化示例，GPL-3.0-or-later。参考了将预测、风险约束及交易摩擦明确建模，并与被动配置对照的做法。本实现用 CRRA 续期梯度调整收益预测，用独立的开盘成交模拟扣除摩擦，源码独立编写。[示例源码](https://github.com/cvxgrp/cvxportfolio/blob/master/examples/hello_world.py) · [PyPI](https://pypi.org/project/cvxportfolio/)
- 作者的早期 PG-DPO 相关仓库，用于对照一次伴随控制恢复与反复重估的区别。未发现明确的开源许可证，源码仅作阅读参考。[PG-DPO](https://github.com/huhjeonggyu/PGDPO)
- QuantConnect 的滚动月度优化示例。其做法是按月用尾随历史计算 Sortino 并配置信号组合。本策略在月初收盘后生成权重，次交易日开盘用 ETF 价格成交。页面仅作流程参考，源码独立编写。[QuantConnect 研究笔记](https://www.quantconnect.com/research/15928/sortino-portfolio-optimization-with-alpha-streams-algorithms/p0)

检索涵盖论文的代码声明、GitHub、PyPI 和 QuantConnect／Quantopian 风格笔记。用过的关键词包括 `"2608.17808" SCAPI code`、`"Self-Consistent Adjoint Policy Iteration" PyPI notebook replication` 和 `CRRA dynamic portfolio choice constrained portfolio optimization`。

## 数据、执行与评估

- 免费 Yahoo Finance 日线，由 `yfinance` 下载并缓存于 `data_cache/`。配置资产为 SPY、QQQ、XLF、XLV、XLE、EFA、VNQ、IEF、GLD 与 BIL。三项状态变量为 21 个交易日的对数总回报之差，分别是 IEF–SHY（国债久期）、HYG–LQD（信用风险）及 SPY–BIL（股票风险）。这些可观察的市场价格因子替代候选说明中的 FRED 利差，因子可能混入久期、流动性和基金跟踪差异。
- 数据预热从 2008-01-02 开始。回测覆盖 2009-01-02 至 2025-12-31。样本内截至 2018-12-31，样本外从 2019-01-02 开始。样本外沿用同一配置与前一日仓位，模型只用每次信号之前已发生的数据滚动更新。
- 每月首个交易日收盘后产生信号，下一交易日开盘成交。按成交日开盘价盯市并确定数量，按每笔买卖金额收取 2 bp 佣金及 5 bp 滑点，由开盘调仓后的资产价值同时覆盖买入和两项成本，现金余额保持非负。允许分数份额。
- 开盘和收盘统一使用 `yfinance auto_adjust=True` 的复权总回报口径。复权份额是总回报模拟单位，分红反映在价格调整中。基准在回测首日开盘买入 SPY 并持有，首笔同样计入摩擦。超额 Sharpe 用 BIL 日收益，首日用开盘至收盘收益。风险与收益指标按每年 252 个交易日年化，换手率按双边成交额除以成交前资产价值年化，交易次数按发生买卖的标的计数。
- ETF 列表固定为样本开始时已经上市的基金。其中包含今天仍存续且历史较长的产品，故仍存在事后选基金和幸存者偏差。基金跟踪误差、开盘流动性、分红复权资料修正、参数不稳定、重叠预测期、高相关资产导致的集中，以及低估冲击成本，均会影响回测解释。

## 前视偏差自检与稳健性

- 信号只读取截至当日收盘的指标与已实现标签。开盘计算成交数量及摩擦，收盘仅用于之后的估值。
- 因子由已结束交易日的 ETF 收盘计算，允许市场收盘数据在次日开盘前完成发布。这个设定只依赖市场行情的发布时点。
- 拆分及分红使用一致的复权开收盘。模型使用价格比率，未来公司行动对过去同一标的产生的一致乘数在比率与等值换算中抵消。Yahoo 对历史行情的个别修正仍可能改变数据。
- 样本内稳健性独立截断数据运行。脚本比较截断样本与完整样本中的样本内权重，须逐项相等。默认设置固定，完整路径保留跨样本边界的仓位。
- `PARAM_COMBOS_TRIED: 5`。默认组合另加四个仅在样本内运行的检验，依次为 100 日窗口、140 日窗口、省略续期梯度迭代的单期策略，以及佣金与滑点均翻倍。稳健性结果由脚本输出，正式 `RESULTS_JSON` 使用默认配置。

## 运行

在本目录中运行，首次运行需要联网获取公开行情。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

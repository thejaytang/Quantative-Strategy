# 924 · 鲁棒单调均值–方差跨资产配置

待审查 · 已回测

每月用美国股票、长期美债、黄金、广义商品和短期美债 ETF 的历史总收益构造多个联合情景模型。在每个模型内，让不利情景获得更高概率，并对偏离原概率的幅度计罚。配置选择在最不利模型下效用最高的组合。约束为纯多头、目标权重合计 100%，BIL 上限 100%，其他资产各 55%。

## 论文与实现

**A robust stochastic control problem with applications to monotone mean-variance problems**，Yuyang Chen, Tianjiao Hua, Peng Luo，2024。预印本采用 arXiv 非独占传播许可 1.0。 [论文](https://arxiv.org/abs/2408.08595) · [全文](https://arxiv.org/html/2408.08595v1) · [许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/license.html)

论文 §2–§4 建立随机系数下的连续时间极大极小控制问题。对手通过布朗运动的测度变换改变终值分布，目标对终值的概率密度比施加二次惩罚。作者用两组倒向随机微分方程（BSDE）求鞍点，并证明在给定假设下其最优控制和最优值与普通均值–方差一致。§5.1 的组合模型假设完备市场、波动矩阵一致非退化、风险溢价及波动有界，且允许符合 BMO 条件的随机无风险利率。§5.2 将相同方法用于带泊松索赔的投资再保险。全文为理论研究，没有实证数据、样本区间、标定步骤或回测结果。

这里将论文式 (2.4) 和 (5.2) 的密度惩罚用于单期有限情景。对由 `n` 个等概率观测组成的某一个情景模型，内层最小化 `sum(qᵢ rᵢ) + (n·sum(qᵢ²) − 1)/(2θ)`，其中 `qᵢ ≥ 0`、`sum(qᵢ) = 1`，`rᵢ` 是组合收益。其等价形式为对截断点 `a` 最大化 `a − 1/(2θ) − (θ/2)·mean(max(a − rᵢ, 0)²)`。平方缺口施加在组合层面，`a` 随组合和情景模型变化。SciPy SLSQP 同时求解权重、各模型截断点以及共同效用下界，以最大化最不利模型的效用。

每个信号使用截至当日的 252 个交易日收益，构造重叠的 21 日复合总收益。除了全窗口，再分别使用最近 63 日和此前相邻的 63 日构造情景，保留各窗口内资产同步变动所体现的协方差和尾部形状。每个情景集重新居中到同一个保守漂移，即全窗口的平均 21 日收益减去 `0.50 × 样本标准差 / √floor(252/21)`。在多头约束下，这相当于逐资产取漂移盒的联合下界。默认风险厌恶 `θ=10`，按小数收益定义。窗口、漂移折减、权重上限和月频执行均由本研究预设。BIL 是有价格和分配变化的短债 ETF。模型采用滚动的单期决策，省略论文的连续时间终值反馈、BSDE、随机利率过程和再保险业务。

## 开源同类实现

- 原论文专用的作者代码或复现包为 none found。查找包括论文及 arXiv 页面、GitHub、PyPI、教程和 QuantConnect/Quantopian 类笔记本。检索词包括 `"2408.08595" implementation code GitHub replication`、`"A robust stochastic control problem with applications to monotone mean-variance problems" Chen Hua Luo code`、`monotone mean variance portfolio Python truncated quadratic utility CVXPY`、`worst case mean variance portfolio Riskfolio-Lib PyPI`、`monotone mean variance portfolio optimization QuantConnect Quantopian notebook`。
- Riskfolio-Lib（BSD-3-Clause）。阅读了 `wc_stats`、`wc_optimization` 和教程 11。参考其区分均值与协方差不确定性的建模方法。该实现支持用重采样或分布假设构造盒形或椭球集合，并求解传统均值–方差问题。本策略用标准误差近似构造漂移下界，用过去的三个联合经验分布表达协方差和尾部形状差异，再对每个分布施加单调均值–方差的密度惩罚。 [源码](https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py) · [教程](https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/Tutorial%2011%20-%20Worst%20Case%20Mean%20Variance%20Portfolio%20Optimization.ipynb) · [PyPI](https://pypi.org/project/riskfolio-lib/) · [许可](https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt)
- Cvxportfolio（GPL-3.0-or-later）。阅读了 `WorstCaseRisk` 对多个凸风险模型取最大惩罚的实现。本策略对多个完整的单调均值–方差效用取下界，各分布内再求最不利的概率权重。两项参考均只采用建模思路，代码独立编写。 [源码](https://github.com/cvxgrp/cvxportfolio/blob/master/cvxportfolio/risks.py) · [许可](https://github.com/cvxgrp/cvxportfolio/blob/master/LICENSE)

## 数据、样本与成交

- 行情来自 Yahoo Finance，由 yfinance 下载 SPY、TLT、GLD、DBC、BIL 的日线及分配记录。`data_cache/` 保存 yfinance 返回的未经策略变换的完整表，CSV 首行为 UTC 下载时间 `# fetched_at=<ISO time>`。冷启动和缓存复跑都读取同一 CSV 表示。 [Yahoo Finance 历史数据说明](https://help.yahoo.com/kb/SLN2311.html)
- 下载区间为 2007-06-01 至 2025-12-31，其中 2009 年前的数据用于预热。样本内为 2009-01-02 至 2018-12-31，样本外为 2019-01-02 至 2025-12-31。跨界延续已有配置和待收分配款。基准为同一 ETF 池按月等权，采用相同成交规则。超额夏普使用 BIL 日总收益；普通夏普用零利率，波动率和双边名义换手按每年 252 个交易日年化。每只 ETF 一次有实质金额的买卖计为一笔。期末按收盘市值估值，无强制平仓。
- 月末最后一个交易日收盘生成信号，默认在下一交易日开盘模拟成交。用当日开盘价和开盘时的可用资金确定零碎份额。每笔买卖的名义金额分别计 2 bp 成本和 5 bp 滑点。成交额计算预留这两项支出，剩余现金无利息且始终非负。
- `auto_adjust=False`。开盘和收盘沿用 Yahoo 的拆股归一口径，信号以 `(当日收盘价 + 当日分配) / 前一交易日收盘价 − 1` 计算总收益。模拟组合对除息日前一交易日持有的份额计入分红和资本利得分配的应收额，除息日收盘纳入估值，默认在 21 个交易日后开盘转为可用现金。BIL 的日总收益在除息日确认，用于计算超额夏普。 [Yahoo Finance 复权说明](https://help.yahoo.com/kb/SLN28256.html) · [yfinance 历史行情参数](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html) · [yfinance Apache-2.0 许可](https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt)

## 稳健性与前视自检

`PARAM_COMBOS_TRIED: 7`。除默认配置外，仅在截断至 2018-12-31 的样本内行情上逐项运行 `θ=8`、`θ=12`、漂移半径 `0.25`、漂移半径 `0.75`、双倍成本与滑点，以及使用一个基准经验分布及点估计漂移的 MMV 对照。默认配置用于唯一一次正式样本外评估。

- **信号滞后。** 截至月末收盘的窗口决定权重，下一交易日开盘才成交。扰动成交日收盘及当天分配，信号和当日换手保持一致。
- **数据可用时间。** 模型只用日价格和已发生的除息分配，无外部宏观或财报发布。开盘可用资金来自已有现金和之前登记的到期应收款。当日除息额在开盘成交以后入估值。
- **拆股与复权。** 开盘、收盘和分配沿用同一拆股归一单位。检查了缓存中 BIL 在 2017-11-30 反向拆股前后的价格连续性。按资产对开盘、收盘和分配施加相同固定倍数后，权重、收益和换手保持一致。组合损益单独计入分配一次。
- **样本内外。** 正式配置事先设定。程序逐日比较完整运行的样本内前缀与物理截断运行，稳健性运行使用截断数据。样本外月末更新依然仅用届时已知的滚动窗口。

在策略目录用以下命令运行回测。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 已知缺陷与局限

- 无独立非作者审查
- 固定 ETF 池为事后选定，存在存续偏差和资产选择偏差。ETF 费用反映于基金价格，投资者税负未模拟。
- 样本外切分为回顾性设定，仍受美国市场历史阶段及样本长度限制。滚动窗口内的市场、波动和利率环境无法覆盖未知冲击。月调仓在快速反转时可能错过调整，趋势反转也可能导致持续换手。
- 重叠收益有序列依赖。标准误差以近似非重叠观测数计算，漂移盒没有校准覆盖率。两个短窗口的联合分布估计噪声较大，实际协方差和尾部损失可能超出历史情景。两项不确定性的合并消融无法识别各自贡献。
- 开盘成交地点和排队、冲击、成交容量及实际交收均为简化。零碎份额、固定成本和滑点，以及用同一开盘处理买卖资金会影响结果。分配的固定现金滞后为简化，可能与实际支付日不同。BIL 有价格、分配和短期利率风险。
- Yahoo Finance 的当前回溯快照可能修订或遗漏价格与公司行为，未保存当时逐日发布的版本或真实支付日。默认对缺失资产日线报错，对所有资产都缺失的会话无法仅凭同步行情识别。
- 离散场景和约束均由本研究设定。没有实现论文的完备市场、随机系数演化、连续自融资控制、两组 BSDE 或泊松索赔再保险。论文中 MMV 与 MV 最优策略相等的定理无法直接用于这里的滚动模型。 [原论文](https://arxiv.org/abs/2408.08595)


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

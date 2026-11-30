# 635_ex_ante_and_scenario_conditional_value_o

研究用途。已回测，待审查。

## 论文与策略思路

- 标题 **Ex Ante and Scenario-Conditional Value of Information in Dynamic Portfolio Choice**
- 作者 **Tom Pohlschmidt, Shihao Zhu**
- 年份 **2026**。[arXiv 2610.14821](https://arxiv.org/abs/2610.14821)

论文在有限期限内比较固定信念、仅观察价格、同时使用价格和辅助信号三种投资者。市场由已知波动率和未知常数漂移的一只股票以及无风险资产构成，投资者连续调整头寸并最大化终端 CARA 期望效用。第 2 至 3 节以正态信念和线性高斯过滤估计漂移，用后验不确定性压低风险头寸。第 4 节固定投资者规则，再按给定真实漂移评价确定性等价，发现学习既可能纠正初始头寸偏差，也可能因反复修正信念而产生波动代价。第 5 节用 R 做五年期限等模型参数的比较静态数值例示，代码可向作者索取。论文无真实市场样本、标的池或实证回测。交易成本、内生注意力及变化的市场结构超出了其模型范围。[论文全文，第 2–6 节](https://arxiv.org/html/2610.14821v1)

这里将漂移过滤扩展到多资产。每月用最近 60 个交易日的 ETF 相对 BIL 日超额收益，在联合正态模型中更新漂移的均值和协方差。先验取论文数值设定的年化超额漂移 4% 和漂移方差 0.09，并将方差用于各资产独立先验。价格观测噪声使用同一窗口估计的协方差，向对角矩阵收缩 20%。批量精度更新等价于在固定观测协方差下逐次做高斯更新。

辅助信号来自联邦基金目标利率区间上限。根据当时已公开的利率相较 63 个交易日前的变动，将信号划为降息、持平或加息，变动阈值为双向 25 基点。在价格窗口之前最多 120 个已结束且互不重叠的月度区间中，按各区间起点已知的政策状态寻找同类历史。至少有 6 个区间才将年化同类平均超额收益作为有噪声的辅助漂移观测。默认给它的精度相当于近期价格窗口与匹配历史中较短时长的 50%，因此政策信号只能得到有限权重。

配置采用月度纯多头均值–方差优化。目标是后验超额漂移减去二次风险惩罚，风险厌恶系数取 4，风险矩阵为年化收益协方差加上一个月尺度的后验漂移协方差。单个风险资产目标权重上限为 40%，其余配置 BIL。连续时间 CARA 策略、香农与齐利斯信息容量模型和固定真实漂移下的确定性等价仅用于理解论文机制。本实现用离散估计、横跨资产的权重约束和实际费用模拟评估其研究假设。

## 开源同类实现

- 同篇论文的公开复现包，none found。检索用词包括 `"2610.14821" github code replication`、`"scenario-conditional value of information" Pohlschmidt implementation`、`Pohlschmidt Zhu portfolio information R code`。官方全文第 5 节说明 R 代码可向作者索取。检索命中的 AI Quant Forge 公开研究笔记只评估其价格学习设定，许可未明，此处仅查阅其方法范围。[论文第 5 节](https://arxiv.org/html/2610.14821v1#S5) · [研究笔记](https://aiquantforge.com/articles/ex-ante-and-scenario-conditional-value-of-information-in-dynamic-portfolio-choic)
- **pykalman**（New BSD）。阅读 `standard.py` 中 `filter_update` 的预测和校正流程，参考在线更新只接收上一后验与当前观测的时间边界。本实现用固定窗口内的正态共轭精度更新来表达逐步过滤，并为按政策状态匹配的旧数据加入受限精度。[GitHub 源码](https://github.com/pykalman/pykalman/blob/main/pykalman/standard.py) · [PyPI](https://pypi.org/project/pykalman/)
- **PyPortfolioOpt**（MIT）。阅读 `max_quadratic_utility` 的收益项与风险项，参考将估计层产生的均值和协方差作为优化输入。本实现用 SciPy 求解，以后验漂移不确定性调整风险，并让 BIL 承接风险权重合计以外的预算。[GitHub 源码](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- **QuantConnect Research**（Apache-2.0）。检索 `QuantConnect Kalman Filter portfolio research` 并阅读其滤波教程，参考过滤器的初始化与定时推进流程。示例过滤对象是交易价差，本实现过滤的是各 ETF 的潜在超额漂移。上述来源均为方法参考，策略代码独立编写。[研究笔记仓库](https://github.com/QuantConnect/Research) · [滤波教程](https://www.quantconnect.com/docs/v2/research-environment/applying-research/kalman-filters-and-stat-arb)

## 数据、成交与样本

- 免费日线来自 yfinance。风险资产为 SPY（美国股票）、EFA（发达市场股票）、IEF（美国国债）、GLD（黄金）、VNQ（REIT）和 DBC（商品期货敞口）。BIL 为短期国库券 ETF，用于防守配置和超额 Sharpe 参照。SPY 自首个策略成交日开盘买入持有，计入同样的买入费用。
- 辅助观察来自 FRED 的 `DFEDTARU` CSV。该序列记录 FOMC 公告的目标利率上限，按观测日期再等两个日历日后才可用于信号，并仅沿时间向前携带已知值。当前 CSV 可能包含历史勘误，运行依赖公开政策决议值。[FRED CSV](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DFEDTARU) · [FOMC 公告](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm)
- 下载区间自 2009 年 1 月起至 2025 年末。回测第一个估值日至最后一个估值日为 2014-01-02 至 2025-12-31。IS 截至 2019-12-31，OOS 为 2020 年至 2025 年。OOS 承接原有头寸，采用同一参数逐月更新。固定 ETF 池由现存产品构建，可能带有 ETF 可用性、事后选样与存续偏差。
- 每月首个交易日收盘计算信号，下一交易日开盘按开盘价格折算成交量。佣金为每一成交腿名义金额 5 基点，滑点另计 5 基点。按扣费后可用资金同比缩放目标，维持非负现金。支持分数单位，换手以买卖名义金额合计除以成交前组合价值计算，并按 252 个交易日年化。成交数以单个资产成交腿计。
- yfinance 以 `auto_adjust=False` 下载拆分统一口径的开盘价、收盘价和分配额。已持有头寸按除息日理论再投资口径计价，开盘相对价格为当日开盘除以前收盘扣除当日已知分配额，盘中变化为收盘除以开盘。该总收益模拟将分配在除息时计入回报，实际派付和再投资日期可能不同。

## 稳健性和前视自查

**PARAM_COMBOS_TRIED: 8**。默认组合加七项仅在 IS 运行的对照，分别为价格窗口 45 日和 75 日、宏观精度比例 0.25 和 0.75、仅价格更新、固定漂移信念和双倍费用。固定信念保留相同的滚动风险估计及头寸约束。另按成交信号时已经知道的政策状态统计 IS 样本数和相对两个过滤对照的事后日均收益差。这个分组是历史路径描述，各组不对应论文中的固定真实漂移或条件期望效用。

- **信号与成交**。月度信号最多读取当日收盘。执行程序检查信号和成交之间的交易日间隔。成交只按开盘时组合价值、目标权重和成本定量，当日收盘仅用于日终计价。扰动成交日收盘的检查确认该笔成交的权重、成交后头寸及剩余现金均相同。
- **数据可用时间**。政策数据先按观测日期加发布缓冲再取用。每个宏观历史区间的状态取自区间起点，区间终点不得晚于近期价格窗口开始前。
- **拆分、分配与复权**。Yahoo 提供拆分统一口径的日线。模型使用相对价格，跨拆分日无需再次应用拆分比例。除息日开盘调整使用前收盘和已知分配额，信号和回报沿用同一口径。检查将重建的日收益与 Yahoo 复权收盘价隐含的日收益对照，并单独抽查 BIL 的反向拆分。
- **IS / OOS**。参数先固定，模型只用当时可见的历史更新。程序比较完整集和截止 IS 的截断集在 IS 的全部目标权重，要求逐项一致。额外扰动 OOS 的价格收益与政策输入，IS 权重保持一致。稳健性模拟仅接收截断集，官方结果始终使用配置默认参数。

## 复现与主要风险

在本目录运行以下命令。数据首次下载到 `./data_cache/`，后续复用。终端输出数据抓取时间、价格处理口径、IS 对照及官方结果，最后一行是 `RESULTS_JSON`。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

政策变动频次低，部分状态很少出现，且利率与资产收益可能共同反映通胀或风险冲击。正态和局部恒定漂移的假设在压力期容易失效。高换手、较宽的开盘价差、停牌、税费、ETF 跟踪误差以及商品期货展期都会影响实盘与模拟之间的差异。收盘到开盘的总收益模型与固定基点成本也简化了实际成交。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

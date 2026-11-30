# 916_ on_accelerating_large_scale_robust_portf

## 研究思路与来源

On Accelerating Large-Scale Robust Portfolio Optimization，Chung-Han Hsieh、Jie-Ling Lu，2024。论文采用 arXiv.org 永久非独占许可。 [论文原文](https://arxiv.org/abs/2408.07879)

论文用历史联合收益情景估计投资组合的对数增长，并允许情景概率在多面体模糊集中变化。配置时最大化最不利概率分布下的期望对数增长，同时将换手摩擦计入目标。第 4 节采用 Yahoo Finance 的 2021–2023 年日度复权收盘价，保留期间持续属于标普 500 的 477 只股票，对缺口做线性插值，并加入固定收益率资产。主实验每季度以此前约六个月的样本重新估计权重，也考察了杠杆、换手约束和不同摩擦水平。 [论文第 2–4 节](https://arxiv.org/html/2408.07879v1)

本实现用最近 126 个完整日收益向量作为联合情景，每个向量的基准概率为 `1/m`。概率总和为一，每个概率在 `[(1−γ)/m, (1+γ)/m]` 内，默认 `γ=0.10`。盒形约束和等概率基准来自同一作者的前作第 5 节，引用的是 CC BY 4.0 的预印本。 [前作](https://arxiv.org/abs/2202.03858)

将最坏情景期望写成线性对偶。对 `log(1 + 组合收益)` 和 `log(1 − 换手摩擦)` 分别取有限条切线的下包络。这个包络是凹对数的上界，切线间隔根据配置的近似误差上限计算。滚动窗口的个别资产收益极值和零收益现金给出收益区间，上一收盘的实际漂移权重给出优化的换手起点。权重仅做多，行业 ETF 在调仓时各自最多占 25%，BIL 可占至 100%，剩余部分持有零息现金。

用九只早期美国行业 ETF 和 BIL 缩小问题规模。保留论文的季度换仓、有摩擦对数目标和概率扰动，采用 SciPy HiGHS 的稀疏线性规划及简化的切线网格。

## 开源同类实现

- Sun 和 Boyd 的 *Distributional Robust Kelly Gambling* 配套笔记本。阅读了更新示例的盒形概率约束、最坏情景权重和 CVXPY 对偶写法。本实现自行推导等概率盒形集的紧凑线性对偶，并加入论文的对数摩擦切线和滚动开盘成交。公开仓库及作者代码入口均未声明代码许可，仅参考方法。 [GitHub 笔记本仓库](https://github.com/QingyunSun/Distributional-Robust-Kelly-Gambling) · [作者代码入口](https://web.stanford.edu/~boyd/papers/robust_kelly.html)
- *MO-book* 的 *Optimal Growth Portfolios* 教程。阅读了 Pyomo 中的逐情景增长、非负权重和剩余现金写法。本实现以概率盒和稀疏线性规划表达稳健目标，教程使用固定情景概率与指数锥。MIT 许可，仅参考模型表达。 [教程源文件](https://github.com/mobook/MO-book/blob/main/notebooks/06/07-optimal-growth-portfolios.ipynb) · [许可](https://github.com/mobook/MO-book/blob/main/LICENSE)
- Riskfolio-Lib 的 PyPI 说明列出了 Kelly 型目标，作为现成组合优化库的对照。许可为 BSD-3-Clause。本实现直接表达盒形概率对偶与两组支撑切线。 [PyPI](https://pypi.org/project/riskfolio-lib/)
- 查阅 SciPy 的 HiGHS 文档，使用 `linprog` 的稀疏不等式、变量边界和求解时限接口。SciPy 采用 BSD-3-Clause。 [接口文档](https://docs.scipy.org/doc/scipy/reference/optimize.linprog-highs.html) · [许可](https://github.com/scipy/scipy/blob/main/LICENSE.txt)

论文同名复现的搜索结果为 `none found`。检索覆盖作者研究页、GitHub、论文配套代码、复现包、PyPI 和 QuantConnect/Quantopian 风格笔记本。主要查询包括 `"2408.07879" github code replication`、`polyhedral ambiguity log optimal portfolio supporting hyperplane linprog cvxpy tutorial`、`Distributional Robust Kelly Gambling Sun Boyd notebook`、`site:quantconnect.com Kelly portfolio optimization notebook` 和 `site:pypi.org distributionally robust portfolio Kelly`。策略代码为独立编写。

## 数据与执行

- 唯一行情来源为 Yahoo Finance，经 yfinance 获取日线和公司行动。原始下载表的 CSV 序列化保存在 `data_cache/`，首行记录抓取时间。标的池为 XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY 和 BIL。对照为 SPY 首个开盘买入后持有，并使用 BIL 的收盘到收盘总收益计算两条路径的超额夏普。 [Yahoo Finance](https://finance.yahoo.com)
- 用 `auto_adjust=False` 取得 Yahoo 已按拆分统一口径的开盘和收盘。以当日开盘价加除息日每股现金分配，再除以前收盘价，得到隔夜总收益倍数。以当日收盘价除以当日开盘价得到日内倍数。两者相乘作为单日总收益倍数。分配按除息日开盘再投资约定计价。
- 预热从 2009 年开始。正式期间为 2010-01-04 至 2025-12-31。样本内为 2010-01-04 至 2019-12-31，样本外为 2020-01-02 至 2025-12-31。样本外延续样本内最后的持仓和现金。每次只用当时已完成的历史窗口更新目标。
- 每季度首个交易日开盘调仓。信号在前一交易日收盘后生成，默认滞后一交易日。先标记原有头寸的隔夜变动，再以开盘美元市值确定目标头寸和成交额。实际成交额双向各收 10 bps 成本与 2 bps 滑点。扣除摩擦后确定目标头寸的金额，令期末剩余现金非负。初始建仓也收费，期末按收盘标记。成交笔数按发生实质金额变化的 ETF 计，换手为买卖绝对金额之和除以成交前组合市值，并按 252 个交易日年化。

在本目录运行以下命令。默认规格输出样本内、样本外、全样本和 SPY 对照，最后一行为 `RESULTS_JSON`。状态为已回测，待审查。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视自检

`PARAM_COMBOS_TRIED: 6`，包括一组正式参数和五组仅在样本内运行的对照。分别改变模糊半径至 0.05 和 0.15、回看窗口至 105 和 147 日，再将执行成本和滑点提高至 20 和 4 bps。正式规格沿用事先固定的配置。

- 信号只截取信号日收盘及以前的收益。分别修改首两个有成交的开盘日收盘价后，各自当天的目标权重、开盘成交额和费用保持一致。
- 日线收益在该交易日收盘后进入情景集。开盘估值使用该时点开盘价，并将当日除息金额视为开盘已知。分配只记入隔夜持有的头寸。没有宏观、财报或后续公布的数据字段参与信号。
- 使用相邻价格的比值，历史统一比例调整在比值中抵消。检查了快照中的拆分日与反向拆分日，并将自行构造的总收益和 Yahoo 复权收盘收益作交叉核对。收盘收益和开盘估值各自使用其时点的行情。
- 单独截断到样本内结束日重跑默认规格，检查其逐日结果与完整路径的样本内段一致。五组对照只接收样本内及预热数据。正式回测没有凭样本外比较重选规格。

## 已知缺陷与局限

- 无独立非作者审查
- 固定 ETF 池是回顾性设定。基金在样本前已成立，选择持续存在的基金仍有存续偏差。行业分类和基金成分会随时间变化，该池无法替代逐日可得的标普 500 个股或流动性排行，并省略了后来独立出来的行业基金。
- 样本内外的时间切分是回顾性研究。样本外为同一段美国市场史上的顺序留出，尚无前瞻或跨市场检验。
- Yahoo 日线及公司行动是当前快照，缺少历史版本、事件公告原始时间戳和实际派息日。除息日开盘再投资近似了总收益，并提前计入实际支付前的分配价值。供应商修订、异常拆分或遗漏分配可能改变历史结果。任何标的存在缺失或无效报价时程序会停止。
- 采用开盘参考价和碎股，假设同一批次卖出所得可用于买入。固定摩擦没有覆盖开盘竞价冲击、价差变化、成交容量、停牌、税费或真实现金结算。零息现金和 BIL 各自独立，BIL 本身有价格和费用风险。
- 论文的 477 只股票、全期成分筛选和插值、固定无风险收益率、杠杆、其他持仓及换手限制、等权对照、非对数效用、原论文的最少切线构造及大规模性能比较均未复现。单日情景目标扣除整笔调仓摩擦，因此较大的成本可能使优化长期偏向现金。 [论文全文](https://arxiv.org/html/2408.07879v1)
- 模糊集只能重新分配已观察到的联合情景，无法涵盖窗口外的冲击，也未刻画时序依赖或波动聚集。切线公差会影响近似解，集中暴露会导致单一行业暴跌或轮动反转时的损失。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

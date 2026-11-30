# 628 · 动态风险子空间的二阶输运

状态为已回测，待 Gatekeeper 审查。标的和成交均用于研究回测。

## 论文与策略

[A Second Order Transport Scheme for Dynamic Portfolio Subspaces under a Varying Risk Metric](https://arxiv.org/abs/2611.20911)，Alejandro Rodriguez Dominguez，2026。参见[第 3.6、4.5、4.6 节及附录 C](https://arxiv.org/html/2611.20911v1)。

论文研究如何在协方差矩阵和可投资子空间同时变化时，保留上一期主动敞口的风险含义。以新协方差为权重的单向 Procrustes 会受到度量变化与子空间法向运动共同影响。论文构造了矩阵几何均值和对称 Procrustes 两种二阶端点方法。理论要求风险矩阵一致正定、路径平滑且子空间秩固定，特征子空间估计还依赖谱间距。论文在构造样例上考察收敛阶，在 48 个行业组合上考察几何误差，并用 48 个行业组合和 100 个规模与账面市值比交叉组合评估投资结果。两组历史数据来自 Kenneth R. French 数据库，分别覆盖 1990-01-02 至 2026-04-30 和 2009-07-01 至 2024-06-28。作者发现目标权重的延续对换手率的影响较大，固定延续程度后不同输运方法的经济差异较小。[论文全文](https://arxiv.org/html/2611.20911v1)

- 每 21 个交易日更新一次，用截至信号收盘的 504 个收益率估计 Ledoit–Wolf 收缩协方差，加入数值稳定项。取前 5 个协方差主方向，按附录 C 的零净权重响应变换构造风险正交基。
- 用截至预定成交日前第 21 个交易日收盘的 252 日复合收益作为横截面动量。以横截面中位数上下 4 倍中位绝对偏差截尾，再去均值并映射到当前主动子空间。样本首日从等权起步。
- 按式 (3.28) 计算相邻风险矩阵的几何均值，对新旧风险正交基的交叉矩阵取正交极因子。将上一期受约束的主动目标输运至当前子空间，并取 75% 输运结果与 25% 当期局部目标。混合后将主动年化风险调至 5%，再沿主动方向收缩至多头可行域。若端点交叉矩阵条件恶化至配置阈值，则回退到当期局部目标，并统计回退次数。
- 本实现采用九只行业 ETF、等权锚及非负权重约束，按开盘价模拟成交。论文使用回溯构造的研究组合、允许空头的总敞口约束，并在日收益模型中按半换手扣费。本回测用独立取得的 ETF 行情执行相同的核心输运公式。数学收敛实验、几何缺陷预测和区块自助置信区间留在原论文中。

## 开源同类实现

- Stefan Jansen 的行业 ETF PCA 教程（MIT）。阅读了代码中以严格滞后窗口估计滚动 PCA 的部分，参考了行业风险结构随时间变化的诊断思路。本实现用收缩协方差和零净权重风险基，增加了跨期输运、主动目标和次日开盘模拟。源码为独立编写。[教程](https://github.com/stefan-jansen/machine-learning-for-trading/blob/main/14_latent_factors/01_pca_equity_sectors.py) · [许可证](https://github.com/stefan-jansen/machine-learning-for-trading/blob/main/LICENSE)
- pyRiemann 的 SPD 仿射不变测地线（BSD-3-Clause）。阅读了 `geodesic_riemann`，用其中点公式核对论文的风险矩阵几何均值。本实现用 Cholesky 坐标和 NumPy/SciPy 独立计算，再按论文将中点投影到两端主动子空间并取极因子。[源码](https://github.com/pyRiemann/pyRiemann/blob/master/pyriemann/geometry/geodesic.py) · [PyPI](https://pypi.org/project/pyriemann/) · [许可证](https://github.com/pyRiemann/pyRiemann/blob/master/LICENSE)
- 原作者代码及专用复现包为 none found。检索词包括 `"2611.20911" GitHub code replication package portfolio transport Dominguez`、`"2611.20911" "Rodriguez" code site:github.com OR site:zenodo.org OR site:osf.io OR site:pypi.org`、`open source GitHub rolling PCA portfolio eigenportfolios Procrustes factor alignment empirical finance notebook QuantConnect Quantopian` 和 `GitHub Python positive definite matrix geometric mean pyRiemann mean_riemann PyPI SciPy orthogonal Procrustes source`。

## 数据和回测约定

- 通过 yfinance 下载 Yahoo Finance 的日频开盘和收盘价，用 `auto_adjust=True` 同步进行拆分和分红复权。标的固定为原始九只 Select Sector SPDR 行业 ETF，即 XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY。SPY 按同一开盘和费用模型买入并持有，仅作基准。BIL 的已实现总收益用于计算超额 Sharpe，不参与信号或可用现金估计。首日绩效从开盘起算，对 BIL 也使用开盘至收盘的收益。行情快照及获取时间保存在 `data_cache/`。[yfinance 下载接口](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 行情从 2007-06-01 起，回测为 2010-01-04 至 2026-04-30。样本内（IS）截至 2017-12-29，样本外（OOS）为 2018-01-02 至 2026-04-30。OOS 沿用 IS 末日的目标状态与实际头寸，按滚动窗口更新其后每个时点可见的估计值。
- 以旧头寸承担隔夜收益。用下一交易日开盘标记旧头寸并确定成交金额和对应的复权份额，新头寸承担成交后的日内收益。买卖均按实际成交金额收取 5 bp 费用及 2.5 bp 滑点，先留足费用再分配开盘资产；现金余额保持非负。允许碎股，剩余现金收益为零，期末按收盘估值。换手率为每次成交金额总和占成交前组合价值的一半，再按 252 日年化。成交笔数按有实际成交的 ETF 计数。
- 标的固定为回测开始前已上市的同系列基金，采用 ETF 实际历史价格，基金内部的指数成分变化反映在该基金的行情中。研究仍有基金选择和存续偏差，固定基准池无法反映后续新增板块单列所带来的机会。Yahoo 历史回溯数据可能修订，复权也近似分红再投资。份额、佣金和滑点为简化模型，未模拟税费和市场冲击。

## 前视自查与稳健性

- **信号滞后**　协方差窗口最晚到信号日收盘，动量窗口另有跳过期。默认于信号后的下一交易日开盘成交。开盘分配仅使用信号、开盘价格和前一日收盘后状态。在真实行情上改变一次调仓日及其后的收盘价，核对了当日开盘成交金额保持一致。
- **数据可得时点**　行情使用完整收盘后的 ETF 日线。策略未读取宏观公布、财报、成分名单或其他有独立公布日的数据。BIL 仅用于同期间的事后绩效比较。
- **拆分与复权**　策略使用同口径的复权开盘和收盘价格，计算同一资产的价格比值。未来公司行动若给整个已观察窗口乘上同一复权系数，该系数在比值中抵消。原始数据修订风险仍然存在。
- **IS/OOS 分离**　程序在截断到 IS 的行情上运行全部对照，并检查同参数重算得到的 IS 权重、收益和成交记录与完整运行在数值容差内相符。参数按论文与配置固定，保留 OOS 作事后评估。

`PARAM_COMBOS_TRIED: 6`，包括默认方案和五个只在 IS 运行的对照。新目标混合权重分别为 0.10 和 0.50，另比较风险加权 Procrustes、每期独立重估，以及把滑点提高到 7.5 bp。SPY 基准与同参数的截断重算不计为参数试验。所有对照保留同一数据、信号与成交规则，相应结果在 `ROBUSTNESS` 输出。

主要研究风险包括主动敞口延续造成调仓迟滞、危机时相关性突变、特征值间距缩小导致风险子空间不稳定，以及多头边界使实际主动风险低于目标。二阶性质源自满足平滑性条件的数学路径，真实滚动估计存在噪声和跳变。

## 运行

在本目录执行：

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

首次运行从 Yahoo Finance 获取数据。程序输出行情获取时间、复权基准、稳健性对照、IS/OOS/全样本及基准指标，并以 `RESULTS_JSON` 结束。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

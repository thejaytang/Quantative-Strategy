# 591 · 符号网络降维与行业 ETF 配置

本策略用于组合研究，当前待 Gatekeeper 审查。

## 论文与策略

**Signed network models for portfolio optimization**，Bibhas Adhikari，2025。 [arXiv](https://arxiv.org/abs/2510.05377)

论文用两套公开股票日价格研究组合降维。第一套包含 21 只代表性股票，覆盖 2020–2024 年。第二套给出与 Google 行情日期对齐的 199 只股票，数据始于 2004 年 8 月，样本截至 2022 年 12 月。作者用上一年日收益筛选资产、估计均值和协方差，再用下一年数据评估含做空及限制做空的 Markowitz 配置和等权配置。论文指出，筛选效果随年份和子集大小而异。 [论文第 3–4 节](https://arxiv.org/html/2510.05377v1)

每月末用截至当日收盘的过去 252 个交易日计算各 ETF 的平均日总收益。对窗口内的每一天，若两只 ETF 当日收益相对各自窗口均值的偏差方向相反，则两者之间存在一条负边。将每只 ETF 的负边总数除以 `252 × (资产数 − 1)` 得到对冲分数。按对冲分数乘以窗口平均收益排序，取前五名。这个排序直接求解论文式（5）在固定子集大小下的可加目标。实现以每天处于均值上方和下方的资产个数计算负度数，省去显式邻接矩阵。 [论文式（4）、（5）](https://arxiv.org/html/2510.05377v1)

本实现把股票替换为九只行业 ETF，把隔年配置改为月度滚动，并用同一窗口的样本协方差求解长多全局最小方差权重。第二阶段的约束是权重非负且和为一，目标中只有方差。基准在相同日期、窗口及成本下对全部九只 ETF 做同样的最小方差配置，用来衡量预筛选对组合的影响。

## 开源同类实现

用论文标题、`Bibhas Adhikari 2510.05377 GitHub code`、`signed financial network negative degree portfolio replication`、`QuantConnect Quantopian uncorrelated assets portfolio` 和 `PyPI Riskfolio-Lib network portfolio` 检索作者页面、GitHub、论文复现、教程与 PyPI。原论文的官方代码为 none found。参考实现提供设计思路，本策略代码独立编写。

- **je-suis-tm/graph-theory，Apache-2.0。** 阅读了其 Euro Stoxx 50 组合笔记本。它用窗口相关性阈值构建图，以退化序构造独立集，并分别求解长多方差目标。本实现采用相同的两阶段思路，按原论文逐日负边频率与均值乘积筛选，再为筛出的子集配置权重，逐月推进信号与模拟成交。 [笔记本](https://github.com/je-suis-tm/graph-theory/blob/master/Portfolio%20Optimization%20project/portfolio%20optimiziation.ipynb) · [许可证](https://github.com/je-suis-tm/graph-theory/blob/master/LICENSE)
- **QuantConnect〈Uncorrelated Assets〉，文档仓库 Apache-2.0。** 阅读了 Python 示例。它用相关矩阵行的绝对值和对资产排序，并在同一批收益上比较两组等权曲线。本实现借鉴了用统一基准评估子集的做法，保留论文的负边方向，在每个独立历史窗口内估计信号，再模拟下一交易日开盘成交。 [教程](https://www.quantconnect.com/docs/v2/research-environment/applying-research/uncorrelated-assets) · [文档仓库](https://github.com/QuantConnect/Documentation)
- **Millington 与 Niranjan 复现仓库，仓库未列明许可证。** 实现用相关及偏相关网络比较中心性和组合特征，作为滚动网络研究的参考。本实现用均值两侧的共动频率定义边，并按可加目标排序。 [复现仓库](https://github.com/shazzzm/partial_correlation_financial_networks)
- **Riskfolio-Lib，BSD-3-Clause。** 查阅其最小风险和图约束接口。本实现以 NumPy 计算负度数、以 SciPy 求解选中子集上的凸二次目标，直接应用论文的降维步骤。 [PyPI](https://pypi.org/project/riskfolio-lib/) · [源码及许可证](https://github.com/dcajasn/Riskfolio-Lib)

## 数据与成交

- 股票行业敞口来自 1998 年首发的九只 Select Sector SPDR ETF。代码固定为 XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV 和 XLY。名单在回测开始前已经公开，免去用现今个股成分补齐历史的问题。结果仍依赖于这组长期存续的基金及其历史行业分类，适用范围为该固定产品组。 [基金披露](https://www.sec.gov/Archives/edgar/data/1064641/000095012312013525/b30061a1nvcsr.htm)
- 免费 yfinance 日线和公司行动缓存到 `./data_cache/`，文件保留实际下载时间。下载使用 `auto_adjust=False`。Yahoo 开盘价及收盘价已按拆分归一，同一标的的价格和份额尺度相消。模拟采用总收益口径，将现金分配与资本利得分配在除息日开盘按该开盘价计入此前持有的份额，近似即时再投资。实际派现与再投资时点可能有差异。BIL 的同口径日收益只用于超额夏普。 [yfinance](https://github.com/ranaroussi/yfinance) · [价格调整说明](https://help.yahoo.com/kb/SLN28256.html) · [发行人分配日期说明](https://www.ssga.com/us/en/institutional/resources/documents/etf-dividend-distributions)
- 行情自 2012-07-02 起作为预热。绩效覆盖 2014-01-02 至 2026-10-30。样本内截至 2025-10-31，样本外边界是 2025-11-01，首个样本外交易日是 2025-11-03。样本外承接样本内最后的配置与资金，逐月使用当时已有的窗口重新计算权重。
- 月末最后一个交易日收盘形成信号，默认滞后一交易日，于次月首个交易日开盘按开盘价同时定量和模拟成交。先计入卖出净额，再按可用现金约束买入，现金余额保持非负。收盘价用于日终估值。允许碎股。手续费 2 bps、滑点 3 bps，买卖两侧均按实际成交名义额计提。闲置现金按零利息处理。
- 指标按每年 252 个交易日年化。超额夏普用相同日期的策略日收益减 BIL 日收益后计算。换手为买卖成交名义额之和除以成交前开盘组合价值，再按日均值年化。成交笔数按每个交易日每只 ETF 的非零买卖计数。

## 稳健性与前视自查

默认配置在读取回测结果前固定。仅在样本内逐一比较回看 210 日和 294 日、子集 4 只和 6 只、手续费及滑点同时翻倍，以及用历史均值单独排序的对照。`PARAM_COMBOS_TRIED: 8` 包括 1 个默认配置、6 个样本内对照和 1 个预先指定的全资产基准。`RESULTS_JSON` 使用默认配置。

- **信号和成交滞后。** 月末窗口的最后一条数据是信号日收盘，成交安排按交易日滞后。改动成交日收盘价，检查目标权重与成交数量保持一致。
- **数据可用时点。** 行情在对应开盘或收盘时点纳入。分配限于已到除息日的公司行动，BIL 只用于事后绩效。逐日比对了分配日期与默认调仓日期，样本内外的行业 ETF 除息日均未与模拟成交日重合。
- **拆分与价格调整。** 归一化拆分尺度在同一标的的收益比率和成交金额中抵消。用逐标的比例变换检查日收益、换手和现金余额的一致性。
- **样本划分。** 对照运行的全部输入在样本内截断。用历史截断重跑默认配置，检查逐日样本内结果与全期运行中的样本内结果相同。滚动估计只读取当次信号窗口。

行业共跌时，日收益反号频率未必能反映尾部相关性。样本均值与协方差对市场状态敏感，排名和最小方差配置可能出现行业集中和高换手。开盘价假设、固定交易摩擦、基金分配处理和历史行情修订都可能影响结果。这个样本外窗口约一年，且为研究设计时划定的历史区间。

## 运行

在本目录执行。首次运行从公开行情下载数据，后续使用本目录缓存。输出包含取数时间、复权口径、样本内稳健性、三个绩效期间与基准，最后一行为 `RESULTS_JSON`。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

# 896_topological_portfolio_selection_and_opti

JOB-20261125-quant-strategy-burn · C263 · 研究用 · 已回测 · 待审查

## 思路与出处

Yuanrong Wang, Antonio Briola, Tomaso Aste（2023），*Topological Portfolio Selection and Optimization*。[arXiv 原文与分发许可](https://arxiv.org/abs/2310.14881) · [ICAIF 会议版，CC BY 4.0](https://discovery.ucl.ac.uk/id/eprint/10182509/)

论文第 3 节在滚动窗口内对多资产日收益同步重抽样。每次用相关矩阵构建一张 TMFG 子图，再按边的出现频率过滤。选股取过滤后无连边的外围节点，权重与各子图平均中心度成反比。第 4 至 5 节用 NASDAQ、FTSE 和沪深 300 成分股的 2010–2019 年收盘对数收益做实验，按 2017 年初分割样本，最终使用 126 个交易日回看和 84 个交易日再平衡。论文对照包含简单持有及其他选股方法，并考察了市场状态和组合大小对结果的影响。

本策略保留重抽样、边频率过滤和反平均度中心性配置。默认每个窗口对全体资产的同期收益行有放回抽样 128 次，每次用带符号的 Pearson 相关系数构建最小生成树。仅保留出现频率严格大于三分之二的边。优先选入所有孤立节点。少于三只时，按过滤后的度数、子图平均度数、配置中的顺序补足。入选资产按子图平均度数的倒数归一化，做多且无杠杆。回看与再平衡间隔沿用论文参数，阈值来自论文示意图，抽样次数和最低持有只数由本实验预设。

## 开源同类实现

在 GitHub、作者所在 UCL 组织、PyPI 及 QuantConnect／Quantopian 笔记索引检索了 `2310.14881 SR-IFN replication`、`Statistically Robust Information Filtering Network`、`Fast-TMFG Python` 和 `correlation minimum spanning tree portfolio centrality notebook`。未发现论文配套的完整回测包。阅读了两个图构建参考，代码均为自行实现。

- **Financial Computing UCL Fast-TMFG（MIT）**。作者之一参与的 TMFG 实现用四节点团和三角面插入建立平面子图，可返回无权邻接矩阵。它说明图构建可以与边频率统计分开。本实验的子图用最小生成树，边数少于 TMFG，并省略团、分隔集和精度矩阵。[GitHub 源码](https://github.com/FinancialComputingUCL/Triangulated_Maximally_Filtered_Graph/blob/main/TMFG_core.py) · [PyPI](https://pypi.org/project/fast-tmfg/)
- **Riskfolio-Lib（BSD-3-Clause）**。其 `connection_matrix` 可从 Pearson 相关距离建最小生成树，`centrality_vector` 用邻接矩阵计算节点度数。本实验在各次重抽样上独立建树，再用联合边频率选资产，并按抽样平均度数加权。图计算使用 SciPy。[GitHub 源码](https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/ConstraintsFunctions.py) · [PyPI](https://pypi.org/project/riskfolio-lib/)

## 数据、样本与成交

- 资产池为 1998 年同时推出的完整九只 Select Sector SPDR 行业 ETF，即 XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY。按发行批次事先定义成员，可避开从当前标普成分股回填历史时对个股幸存者的筛选。SPY 为买入持有基准，BIL 的日总收益为超额夏普的短债代理。[Yahoo Finance 的发行历史](https://finance.yahoo.com/news/15-most-important-etfs-185102641.html)
- 日行情与除权事件由 yfinance（Apache-2.0）从 Yahoo Finance 公开图表端点取得。`data_cache/` 保留每只资产从 yfinance 返回的原始表格 CSV，首行记录 UTC 抓取时间。程序按 SPY 日历对齐，并报错处理缺失或无效价格。[yfinance 许可证](https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt)
- 行情从 2008-01-02 开始预热。回测覆盖 2010-01-04 至 2025-12-31。样本内为 2010-01-04 至 2016-12-30，样本外为 2017-01-03 至 2025-12-31。两个区间连续运行，仓位跨分界日延续。
- 信号只使用截至交易日 *t* 收盘的窗口，按第 *t+1* 个交易日开盘价确定份额并模拟成交。先减仓，再用剩余现金和减仓所得为增仓付款，现金不足时同比缩减买入。佣金与滑点按买卖各笔名义金额分别计 10 和 10 个基点。空闲现金收益为零。
- `auto_adjust=False` 保留 Yahoo 拆分归一的开盘价和收盘价。现金股息及资本利得分配按除息日开盘价对隔夜持有的份额合成再投资。收盘信号使用同口径对数总收益。SPY 采用相同计价、首日开盘入场并负担相同费率。换手为买卖名义金额之和相对成交前组合价值的年化比例，成交数按发生买卖的资产计数，合成分红再投资不计入。夏普、波动率和复合增长率按每年 252 个交易日年化，超额夏普按逐日扣除 BIL 收益后重新计算。

在本目录运行

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性及前视自查

`PARAM_COMBOS_TRIED: 6` 包含一组正式配置和五组样本内变体。变体分别使用 105 或 147 日回看、60% 或 75% 边频率阈值，以及佣金和滑点各 20 个基点。变体只运行至样本内最后一个交易日。正式配置和切分在运行前固定，`RESULTS_JSON` 始终使用正式配置。

- **信号与成交时序**。每个成交日的信号窗口在前一交易日收盘结束。模拟成交仅依赖开盘价、此前仓位及当时可用的现金。修改首个成交日及以后收盘价的检查中，当日目标权重和开盘份额均一致。
- **公开时间**。图信号使用交易日收盘后已公布的行情。除息调整以当日生效的已公告分配为基础。BIL 的已实现日收益只用于事后统计。策略未使用财报、宏观数据或指数成分未来变更。
- **拆分与调整**。拆分统一计量单位，同一资产在一个拆分前区间内的价格和分配同比缩放时，收益和成交名义金额保持一致。模拟成交不读取同日收盘价来生成调整后开盘价。
- **样本分割**。图每次只读取滚动历史，没有全样本拟合。将输入截断至样本内后执行同一套正式配置，目标权重、日收益和成交序列与完整运行的样本内前缀一致。

## 已知缺陷与局限

- 无独立非作者审查
- 固定发行批次避免了逐股幸存者回填，但基金家族、美国大盘范围和研究区间均为回顾性选择。行业分类和 ETF 底层敞口可变，且后设行业产品未进入该发行批次，结论有范围限制。
- 2017 年分界沿用原论文，延长至 2025 年的样本外为历史留出期。分界和报告期均可在研究当下知悉，且样本外的一部分早于论文发表时间。
- 九只 ETF 的截面远小于论文的成分股样本。未复现论文的 TMFG、加权稀疏相似度矩阵、传播性介数或绝对相关权重，也未复现英国及中国市场、多个起始点、变阈值组合规模实验和全部对照组。三只资产的最低配置规则可能加入有稳定连边的节点。[论文方法与实验](https://arxiv.org/abs/2310.14881)
- Pearson 相关性只能描述线性共变，逐日重抽样忽略收益和波动的时间依赖。小截面的边频率对窗口、阈值和市场状态敏感。外围配置仍可能集中在少数行业并与基准有系统性行业和市值敞口差异。
- 行情为当前版本的历史快照，供应商可能修订价格、拆分、分派及公司行动记录。拆分日期和分配可能存在供应商口径差异，特殊分派按供应商表格处理，无法恢复各日原始数据版本。
- 模拟使用分数份额、开盘价及固定滑点，未估计开盘成交量、成交冲击、税费或结算约束。除息开盘再投资是总收益近似，忽略真实支付日和实收款可用时间。现金不计息，BIL 收益含 ETF 行情波动和基金费用。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

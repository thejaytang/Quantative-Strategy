# C424 行业 ETF 核心—外围组合

每月用行业 ETF 的日收益建立相关网络，以随机游走在候选子集内的留存概率衡量外围程度。选入网络外围的五只 ETF 并等权配置，基准为同一资产池的月度全等权组合。两者使用相同成交、分配款和费用规则。

已回测，待 Gatekeeper 审查。

## 论文与研究设计

- Imran Ansari, Charu Sharma, Akshay Agrawal, Niteesh Sahni（2024），*A novel portfolio construction strategy based on the core-periphery profile of stocks*。arXiv 非独占发行许可。 [预印本](https://arxiv.org/abs/2405.12993)
- 同一团队于 2025 年发表期刊版，加入美国标普 500 日频样本。CC BY-NC-ND 4.0。 [Scientific Reports 期刊版](https://www.nature.com/articles/s41598-025-20777-1)

预印本使用 2014 年印度 NIFTY 100 的逐笔数据，聚合成 30 秒 VWAP，另使用 2014 至 2021 年 NIFTY 500 日价。日频先用过去 125 个交易日的对数收益估计 Pearson 相关，再逐边过滤成 PMFG，通过 De Rossa 或 Rombach 算法识别外围股票。论文比较 5、10、20、30 只股票的等权与 Markowitz 组合，并在重叠窗口评估最长 125 个交易日的表现。

这里保留 De Rossa 外围子集、125 日窗口、5 个标的及等权思路。用有符号亲和度 `(1 + ρ) / 2` 建图，按 TMFG 从四节点团开始，每次将剩余节点插入边权增量最大的三角面，最后得到 `3n−6` 条边。De Rossa 从加权度最低的节点出发，逐步加入使子集留存概率最低的节点。对留存概率为零的节点，以同一窗口内的均值/波动率降序打破并列，再按代码字母序排序。图构造的并列也按代码字母序处理。 [TMFG 预印本，arXiv 非独占发行许可](https://arxiv.org/abs/1505.02445)

## 开源同类实现

- 论文作者公开仓库，未见代码许可证。阅读了 `pmfg.m`、`Rossa_model.py` 与 `financial_ratios_uniform.m`，确认了逐边平面检验、`cpnet` 包装器及按起始窗口汇总后续收益的用法。这里采用 TMFG 与独立编写的留存概率公式，模拟单条连续持仓路径。 [Portfolio_optimization](https://github.com/Imran10896/Portfolio_optimization)
- 相关图组合研究笔记，未见代码许可证。阅读了 `src/backtester.py`，参考其滚动估计、权重自然漂移与按成交额计费的研究设计。这里用下一交易日开盘价逐标的定量成交，并显式限制可用现金。 [graph_portfolio_optimizer](https://github.com/bball2591/graph_portfolio_optimizer)
- `cpnet` 的 PyPI 发行元数据标为 MIT，源码仓库当前标为 Apache-2.0。其 De Rossa 实现可输入加权图，并随机处理并列。本实现直接按预印本的子集公式计算，固定并列顺序。 [PyPI](https://pypi.org/project/cpnet/) [源码仓库](https://github.com/skojaku/core-periphery-detection)
- Fast-TMFG（MIT）的示例使用平方相关。这里保留相关系数的符号顺序，在小型资产池内直接重算剩余节点与三角面的增量。 [PyPI](https://pypi.org/project/fast-tmfg/) [源码仓库](https://github.com/FinancialComputingUCL/Triangulated_Maximally_Filtered_Graph)
- Quantitative Finance Lab 行业相关网络教程（仓库 MIT）比较了树和较密的平面图，也讨论外围筛选的行业倾斜。这里的权重只由 De Rossa 排序与等权规则决定。 [教程笔记本](https://ramtin-asadi.github.io/Quantitative-Finance-Lab/notebooks/17_network_portfolio.html) [源码仓库](https://github.com/ramtin-asadi/Quantitative-Finance-Lab)

以上均为只读研究参考，代码为独立实现。另查找了 `core periphery stock portfolio PMFG replication QuantConnect Quantopian` 与 `PMFG planarity network portfolio PyPI`。

## 数据、执行与复现

- 通过 yfinance 读取 Yahoo Finance 的免费日频 OHLC、现金分配及拆股记录。资产池为回测开始前已全部上市的 11 只 Select Sector SPDR ETF。BIL 的同日含分配收益仅用于报告超额夏普。数据从 2018-07-01 开始预热。回测为 2019-03-01 至 2025-12-31，样本内截止于 2022-12-31，其后的交易日属于样本外。样本外沿用上一个交易日的持仓和现金。
- 月末美国市场收盘后锁定信号，默认滞后一个交易日，在下一交易日开盘价上计算数量并成交。开盘先卖后买，买入金额按扣除费用后的现金等比例缩放。成本与滑点分别为单边 5 和 5 个基点，按开盘名义成交额扣除。未投资现金利率为零。
- `auto_adjust=False` 的开盘和收盘价采用 Yahoo 拆股调整口径。信号收益用当日收盘加除息日每单位现金分配，与前收盘比较。除息日前持有份额于除息日收盘计提应收款，45 个自然日后在首个可用交易日开盘转为现金。开盘定量无需当日收盘，也无需后复权系数。 [Yahoo Finance 历史行情口径](https://finance.yahoo.com/quote/XLK/history/)
- 运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。缓存按标的和日期保存 yfinance 返回表的原样 CSV 序列化，首行记录 UTC 抓取时间。若固定资产池中有价格断档，程序停止并指出缺失数据。报告的换手率为双边名义成交额相对开盘组合市值的年化比例，成交笔数按每只 ETF 的一次非零买卖计。夏普、波动率与复合增长按每年 252 个交易日计算。
- `PARAM_COMBOS_TRIED: 6`。默认组合为 125 日、5 只。样本内分别单独试验 105 日、145 日、4 只、6 只，以及用完整相关矩阵的平均绝对相关度选取外围的替代规则。默认组合作为正式报告，基准参与对比且不计入参数组合数量。

## 前视自查

- **信号与成交**。滚动估计包含信号日收盘，严格排除后续收益。下一交易日开盘定量只用该开盘、既有仓位和当时可用现金。同日收盘用于日终估值和将来的信号。
- **信息发布时间**。收盘价与当天除息分配只进入收盘后计算，现金分配只在模拟到账后用于买入。BIL 同期收益只参与事后统计。
- **拆股与复权**。模拟以拆股调整后的份额及同口径价格计算金额。统一改用另一份额尺度时，名义金额、收益和排序不变。持仓无需在拆股日以比例再次调整。
- **样本隔离**。稳健性组合只运行至样本内截止日期。正式参数事先固定。样本外各月允许在窗口内使用当时已发生的日收益重新估计相关性。

## 已知缺陷与局限

- 无独立非作者审查
- 固定 ETF 家族由研究者事后选择，可能承受存续和产品选择偏差。底层股票的历史变动由基金价格间接反映，本研究未重建逐期股票成分，也未覆盖终止基金。行业 ETF 节点较少，外围占比较大，存在行业集中和共同权益风险。
- 样本内与样本外分界为回顾性设定，两个区间属于同一个美国 ETF 面板。相关性会随市场制度变化，Pearson 相关无法刻画尾部依赖。
- 模拟允许零碎份额、开盘即时成交和卖款即时再用。固定成本与滑点无法覆盖开盘竞价深度、冲击、税费、结算以及容量限制。现金分配按固定天数模拟到账，会偏离实际支付日。
- Yahoo 历史价格和公司行动可能补录或修订，缓存提供下载时点快照，无逐日数据版本存档。供应商遗漏报表或多个标的同时缺少同一交易日的情况仍可能影响结果。
- TMFG 的三角面插入顺序及其弦图约束会改变保留边和外围排名。省略原文的逐股 PMFG、Rombach 和混合中心性方案、Markowitz/风险平价、30 秒日内及多持有期检验，还有随机网络和重叠窗口的显著性分析。该行业级回测用于研究外围选取规则在实施约束下的表现。

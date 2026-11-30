# 779_asset_pre_selection_for_a_cardinality_co

研究策略，已回测，待审。

## 研究思路与论文

将美国大盘指数的收益压缩到较少的行业 ETF 上。每次调仓先用过去 756 个交易日的日对数总回报拟合 SPY。采用论文的无截距最小绝对偏差前向选择（FS-LAD(n)），每轮选入对上一轮残差拟合后平均绝对误差最小的候选基金，再对全部已选基金重新拟合，直到选出 10 只。单变量筛选通过加权中位数求解，多变量更新通过 HiGHS 求解 LAD 的对偶线性规划。

对选出的基金再拟合起始权重，将各基金归一为 1 后构造买入持有路径，最小化组合与目标日对数回报之差的均方误差，加上 5 倍平均误差的平方。权重和为 1，每只基金的目标权重至少为 0.1%。权重在调仓之间随价格漂移。

来源为 N. Meade, C. A. Valle, J. E. Beasley（2025），*Asset pre-selection for a cardinality constrained index tracking portfolio with optional enhancement*。[arXiv](https://arxiv.org/abs/2503.18609) · [实际采用的 2025 年 v1 全文](https://arxiv.org/pdf/2503.18609v1)

论文用 2005-01-03 至 2023-12-29 曾进入标普 500 的 822 只股票构造历史成分池，比较前向加入和后向剔除、OLS 和 LAD、有无截距共八种筛选方法。论文指出，前向选择受早期入选结果影响，增强目标在样本外也有衰减。本实现取论文的前向 LAD、滚动估计、对数路径跟踪误差和均值罚项，改用 SciPy SLSQP、固定 ETF 池和基金总回报口径。正式规格的年增强目标设为 0，增强替代试验按论文把年增强目标换算为日对数增量，同时用于预选和配权。

## 开源同类实现

- Palomar 的 Python 指数跟踪教程用主化最小化的稀疏惩罚联合选股和配权，并比较了对权重漂移的建模方式与两阶段重新拟合。本实现参考逐窗评估和区分固定权重与权重漂移的思路，采用论文的硬性基数与残差前向选择。相关 R 包采用 GPL-3.0。[Python 教程](https://portfoliooptimizationbook.com/python-code/python-index-tracking.html) · [sparseIndexTracking 源码](https://github.com/dppalomar/sparseIndexTracking)
- QuantConnect 的 QQQ 稀疏优化教程使用特定日期的 ETF 成分、Huber 下行风险及单独的历史评估区间。这里借鉴记录候选池形成日期和对齐基准收益的做法，采用固定的历史 ETF 池、绝对偏差预选、对称平方误差配权和独立实现的次日开盘成交。[QuantConnect Sparse Optimization](https://www.quantconnect.com/docs/v2/research-environment/applying-research/sparse-optimization)
- skfolio 使用 `WalkForward` 将训练窗口与随后评估窗口隔开，其基数约束可通过混合整数优化求解。本实现自行滚动拟合，用回归预选将筛选和权重优化分开。skfolio 采用 BSD-3-Clause。[GitHub](https://github.com/skfolio/skfolio) · [PyPI](https://pypi.org/project/skfolio/)
- 论文配套仓库提供价格与成分进出日期，未提供求解代码或上游价格提供方说明。本实现独立编写代码，行情和分配数据均由 yfinance 抓取。[作者配套仓库](https://github.com/cristianoarbex/cardinalityPortfolioData)

检索覆盖原论文编号和作者的 GitHub 复现包、Python 稀疏指数跟踪教程、QuantConnect 与 Quantopian 示例，以及 PyPI 的固定基数和滚动评估工具。上述参考均仅用于比较方法与实现思路。

## 数据、成交与样本

- 候选池固定为标注截至 2011 年 11 月的 S&P 指南中美国大盘行业和窄行业两组共 18 只 SPDR ETF，名单写入配置。SPY 是跟踪目标和基准，BIL 的日总回报用于超额 Sharpe。行情、拆分和现金分配使用 yfinance 免费日数据，按请求范围缓存于 `data_cache/`。首次获取需要联网。[S&P 产品指南](https://www.spglobal.com/spdji/en/documents/additional-material/sp-indices-fa-us-index-funds-and-exchange-traded-funds-201111.pdf)
- 2012-07-02 起下载预热数据，正式样本为 2016-01-04 至 2025-12-31。IS 截至 2020-12-31，OOS 为 2021-01-04 至 2025-12-31。OOS 连续承接 IS 最后的组合和应收分配。滚动估计可纳入 OOS 中已经发生的观测，参数自始固定。
- 季度首个交易日开盘换仓；默认使用前一个交易日收盘时点以前的数据。按成交开盘价和开盘可用现金计算允许的买卖数量。双边佣金各 2 bp，买卖方向各加 3 bp 滑点。成交费用在资金约束内扣除。允许碎股和零收益现金，期末按收盘价估值。
- Yahoo 的 `auto_adjust=False` 日开盘价和收盘价沿用 Yahoo 的拆分归一口径。信号日总回报以当日收盘价加当日除息分配并除以前收盘价计算。成交使用开盘报价，持有者在除息日收盘以应收额计入分配，模拟 20 个交易日后转成可用现金。SPY 基准首日开盘买入，随后用分配当日再投资的总回报计算，忽略基准费用。BIL 收益仅在事后计算超额指标，其首日也采用开盘至收盘回报。
- 换手率为按开盘名义价值计的买卖总额除以当时可用现金与旧仓开盘市值之和，再按 252 日年化。交易笔数按发生买或卖的基金逐笔计，包含初始建仓。跟踪误差以相对 SPY 的日主动收益均方根年化。

## 稳健性与前视自查

累计运行 10 组不同配置。其中 5 组属于先前的后向 OLS 实验。发现库内策略 776 已采用同一预选与配权方法后，改用论文的前向 LAD 分支以研究另一种选基机制。当前脚本运行 5 组前向 LAD 配置。正式规格为 10 只 ETF、756 日窗口、季度调仓及零增强目标。其余四组仅运行到 IS 末日，分别测试基数 8 和 12、佣金与滑点同时加倍、年增强目标 5%。正式结果取配置中的默认前向 LAD 参数。

- 信号滞后。回归和权重拟合的最后一行是信号日收盘，最早在下一交易日开盘成交。成交函数接收当日开盘价和可用现金。成交日收盘价仅参与收盘估值及随后信号。
- 信息发布时间。模型只用每日已经收盘的价格和当日已生效的分配。除息日分配计入应收而非当日开盘购买力，按配置延迟结算。BIL 仅用于事后计分。
- 拆分和复权。原始成交报价采用 Yahoo 的拆分归一尺度，成交数量也按相同尺度表示。历史总回报以相邻收盘价之比计算，未来拆分对相邻价格与相应现金分配的共同缩放在收益和成交金额中抵消。
- 样本切分。稳健性模拟的输入截断至 IS 末日。正式模拟每次仅使用尾随数据拟合，IS 与 OOS 在固定日期分段计分。单独截断数据运行默认参数，所得 IS 路径与正式回测的 IS 路径逐日一致。

## 局限与风险

历史产品名单降低了用当前成分回填的风险。回测只涵盖这一发行商的固定产品集合，仍受基金产品选择和 Yahoo 历史覆盖的影响；后续新行业未加入候选池。部分窄行业基金覆盖范围超出标普 500，行业分类重组与特殊分配也可能造成暴露跳变与跟踪偏差。2016 年 XLF 实物分配沿用 Yahoo 类似拆分的处理方式，其经济效果近似将实物分配价值并入 XLF。前向选择依赖早期入选基金，多变量相关性变化可能影响后续组合。开盘报价、固定成本、碎股规则与固定分配结算滞后是研究近似，无法刻画流动性、市场冲击、税负或实际到账日。[XLF 实物分配公告](https://www.sec.gov/Archives/edgar/data/1064641/000119312516698468/filename1.htm)

## 运行

在本策略目录运行以下命令。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

程序输出 IS、OOS、全样本及 SPY 对照指标、仅含 IS 的稳健性结果和参数试验计数。最后一行为 `RESULTS_JSON`。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

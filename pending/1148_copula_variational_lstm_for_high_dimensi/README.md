# 1148_copula_variational_lstm_for_high_dimensi

研究状态为已回测，待审查。

## 思路与论文

Jia Xu、Longbing Cao（2023），《Copula Variational LSTM for High-dimensional Cross-market Multivariate Dependence Modeling》。[arXiv 原文](https://arxiv.org/abs/2305.08778) · [论文全文](https://arxiv.org/pdf/2305.08778) · [arXiv 非独占分发许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

论文把变分 LSTM 的序列编码与加权截断正则藤 Copula 结合。Copula 用于刻画潜变量之间的相关与不对称依赖，较弱的条件边可由独立 Copula 替代。作者使用 Yahoo Finance 的八个股指和八个兑美元汇率，用 2016 年 1 月 4 日至 2018 年 12 月 28 日的 780 条日收益训练，以 2019 年 1 月 7 日至 12 月 27 日的 246 条日收益作样本外评估。模型以日收盘对数收益作输入和输出，在训练样本中选取藤截断阈值 0.05，训练设定为 500 个轮次。组合实验采用等权及方向信号，评估还包括收益预测误差和 VaR 覆盖检验。

本策略保留跨市场联合收益预测与依赖估计两部分，使用候选 C609 的美国上市跨资产 ETF 组合。将每只 ETF 的 5、21、63 个交易日总回报映射为岭回归训练窗内的正态分位数，联合预测自预计成交开盘起未来 21 个交易日的开盘到开盘对数总回报。另以截至信号日的 126 个交易日收益秩估计高斯 Copula 相关矩阵，向单位矩阵收缩，再以各资产收益波动换算到与预测期同一尺度。每月用预测收益和风险协方差求解全额、纯多头的均值方差目标权重，单只目标权重上限为 45%。

## 开源同类实现

论文署名代码或完整复现包未找到。检索词包括 `"Copula Variational LSTM for High-dimensional Cross-market Multivariate Dependence Modeling" Jia Xu Cao code GitHub`、`site:github.com WPVC-VLSTM Jia Xu Longbing Cao`、`"WPVC-VLSTM" code replication implementation repository`、`QuantConnect Quantopian copula portfolio allocation gaussian cross asset copula tutorial notebook` 和 `PyPI pyvinecopulib regular vine copula fitting tutorial`。下列资料仅供方法参考，脚本为独立实现。

- pyvinecopulib（MIT）。阅读了其秩伪观测、藤结构拟合及配对 Copula 家族选择的示例。它实现了论文所用的正则藤类别，论文还将依赖模型放在 LSTM 潜变量的变分后验内。本策略沿用边际分位数与依赖结构分开估计的思路，在可观察的 ETF 收益上估计单一高斯 Copula。[GitHub](https://github.com/vinecopulib/pyvinecopulib) · [PyPI](https://pypi.org/project/pyvinecopulib/) · [拟合示例](https://pyvinecopulib.readthedocs.io/en/main/examples/02_vine_copulas.html)
- SDV Copulas 的 `GaussianMultivariate`（所阅主分支为 Business Source License 1.1，后续转换许可为 MIT）。参考先拟合边际、再在正态分位数空间估计相关性的流程。本策略使用经验秩、滚动相关收缩和独立的期限收益预测，不引入该包或其源代码。[实现](https://github.com/sdv-dev/Copulas/blob/main/copulas/multivariate/gaussian.py) · [许可](https://github.com/sdv-dev/Copulas/blob/main/LICENSE)

## 数据与样本

- ETF 池为 SPY、EFA、EEM、IEF 和 GLD，分别覆盖美国股票、海外发达市场股票、新兴市场股票、美国中期国债及黄金。BIL 只用作超额夏普比率的短期国债代理。等权基准使用同一 ETF 池、再平衡日及交易费率。
- 日线为经由 yfinance 下载的公开行情。缓存保存 yfinance 原始返回表的未删列 CSV，每个文件首行为 `# fetched_at=<ISO time>`。输出 `DATA_FETCHED_AT` 为这批缓存中最晚的实际抓取时间。[Yahoo Finance](https://finance.yahoo.com/)
- 2008 年起的数据用于模型预热。回测为 2013-01-02 至 2025-12-31，样本内截至 2019-12-31，样本外自 2020-01-02 开始。样本边界处连续计算现金与头寸。
- `auto_adjust=False`。开盘和收盘用 Yahoo 已按拆股统一口径的报价，现金分配额用除息日的股息及单列资本利得分配。无二次拆股调整。模型收益由相邻价格、现金分配和历史累积收益之差计算。BIL 比较收益采用相同的总回报口径，首日从开盘起算。

## 调仓与前视自检

- 信号滞后。每月首个交易日开盘成交。默认信号只使用上一交易日收盘及之前的数据。成交金额以当日开盘与当时可用现金确定，先卖后买。买入金额按可用现金同比例缩减，现金不低于零。每笔成交扣除单边 2 bps 费用和 3 bps 滑点。
- 数据可得性。收盘与除息日分配额进入该日收盘信号。模拟把除息分配额计入上一日收盘时的头寸，于除息日开盘成交之后贷记现金。当日收盘价只用于收盘估值，BIL 不参与择时或定权。模型未使用宏观数据或财务报表。
- 拆股与复权。信号由总回报比例构成，成交规模只取开盘名义价值。当更晚的拆股使更早区间的报价和每份分配额同比重标时，该区间的收益比例和成交名义价值不变。
- 样本内外隔离。样本内训练窗只纳入预测期终点开盘已经过去或已到达的标签，分位数映射也仅在该训练窗拟合。样本外将回归训练及其分位数映射固定在样本内截止日，波动和 Copula 相关估计继续用信号日及之前的滚动数据更新。稳健性试验只读取截至样本内末尾的价格前缀。脚本逐日核对默认策略在该前缀和全样本运行中的样本内结果。

## 运行与稳健性

在本目录执行以下命令。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

合计运行 6 组参数设置。样本内敏感性单独将风险估计窗改为 84 和 168 个交易日，将基准岭惩罚 0.25 改为 0.15 和 0.40，并将手续费和滑点同时加倍。输出先列出样本内敏感性结果，再报告固定默认参数的样本内、样本外、全期和全期等权基准。换手为全年化买卖总成交额与成交前开盘组合价值之比，成交次数按逐资产买卖腿计算。最后一行为 `RESULTS_JSON`。

## 已知缺陷与局限

- 无独立非作者审查
- 固定的 ETF 池由研究时人工选定，均为样本末尾仍存在的基金。缺少逐时点候选池和退市基金，存在幸存者偏差和资产选择偏差。
- 样本外切分是回顾性划分。附近参数与成本情景只在样本内运行，无法消除研究设计的数据挖掘风险。相邻日的 21 日标签重叠，训练的有效独立样本量小于行数。
- 此处是跨资产特征和高斯 Copula 的低维简化。未复现原文的变分 LSTM、潜变量、多族配对 Copula、藤结构选择与截断、原股指和外汇组合、日频等权方向规则及 VaR 覆盖检验。高斯 Copula 对称，对极端共跌、突发制度变化和其他尾部依赖的刻画有限。
- Yahoo Finance 为事后抓取的历史快照，可能修订历史报价、拆股和分配记录，也缺少逐时点数据版本。只检查各 ETF 交易日期一致，无法单独识别数据源对全池共同漏报的日期。
- 模拟以开盘价加固定成本估算成交，允许碎股与同一开盘卖出后使用所得资金，忽略实际结算约束、市场冲击、买卖价差的时变和税费。分配额于除息日收盘计入现金，实际付款日可能更晚。闲置现金不计息，BIL 本身有费用与市场价格波动。

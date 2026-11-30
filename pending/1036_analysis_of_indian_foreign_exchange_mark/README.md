# 1036 印度卢比交叉汇率的趋势持续性与外汇动量

研究回测，待 Gatekeeper 审查。

## 论文与策略

Analysis of Indian foreign exchange markets: A Multifractal Detrended Fluctuation Analysis (MFDFA) approach，R.P.Datta，2023。预印本采用 arXiv 非独占分发许可。 [论文](https://arxiv.org/abs/2306.16162) · [全文](https://arxiv.org/pdf/2306.16162) · [许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

论文使用印度储备银行 1999-01-06 至 2018-07-24 的 4,726 个日度观测，分析 USD、GBP、EUR 和 JPY 对 INR 的对数收益。先对收益去均值并累积，再从两端划分各尺度的不重叠区段，逐段拟合局部趋势。从波动函数与尺度的双对数斜率估计广义 Hurst 指数，并用全样本的谱宽、百次随机洗牌和傅里叶相位随机化，区分厚尾与时间相关性的贡献。论文在美元和日元中主要发现厚尾效应，英镑和欧元还表现出时间相关性的贡献。论文的研究对象是汇率统计性质，月度持仓规则是候选 C466 提出的研究假设。

本策略保留论文的双端分段和多尺度拟合，仅估计二阶的 `h(2)`，即线性去趋势波动分析（DFA）。每个汇率使用最近 378 个有效对数收益，尺度为 16、20、25、32、40、50、64 个观测。月初在 `h(2) > 0.50` 且最近 60 个有效观测的累计对数收益为正的货币中按动量排序。前两名各获 50% 目标权重，空余权重持为零息美元现金。信号使用 INR 计价的即期汇率，仓位使用美元计价的对应基金。只做多，禁止借款。

## 开源同类实现

- LRydin/MFDFA（MIT）用于核对先积分、双端分段、区段线性拟合以及二阶波动的聚合方式。项目教程用已知 Hurst 指数的模拟过程说明双对数斜率拟合。本策略按论文公式独立编写 NumPy 计算，只保留 `q=2`，尺度窗口和调仓逻辑由配置指定。 [GitHub](https://github.com/LRydin/MFDFA) · [源码](https://github.com/LRydin/MFDFA/blob/master/MFDFA/MFDFA.py) · [教程](https://mfdfa.readthedocs.io/en/latest/) · [PyPI](https://pypi.org/project/MFDFA/) · [MIT 许可](https://github.com/LRydin/MFDFA/blob/master/LICENSE)
- fathon（GPL-3.0-or-later）把波动估计与指定尺度区间的双对数回归拆成两步，并将反向分段设为可选。本文每次固定采用双端分段和相同尺度，引用统计原理，未引入其代码或依赖。 [GitHub](https://github.com/stfbnc/fathon) · [源码](https://github.com/stfbnc/fathon/blob/master/fathon/mfdfa.pyx) · [PyPI](https://pypi.org/project/fathon/) · [GPL 许可](https://github.com/stfbnc/fathon/blob/master/LICENSE)
- hurst-strategy 的公开说明提供了滚动持久性筛选和错开信号的组合案例，仓库未标明许可证。本策略独立实现，使用论文的 DFA 代替案例的 R/S 估计，以 INR 汇率的正动量排序，并以次日开盘定量成交。 [公开说明](https://github.com/GabrielisLOgic/hurst-strategy/blob/main/README.md)
- `none found` 表示未找到 Datta 原文的代码或同一 INR 策略的复现包。论文第 19 页的代码可用性声明也无配套代码。检索词包括 `2306.16162 R.P.Datta MFDFA GitHub replication`、`MFDFA LRydin fathon PyPI tutorial` 和 `Hurst DFA forex momentum notebook QuantConnect Quantopian GitHub`。本策略未复制或导入外部策略代码。

## 数据与成交

- 数据全部来自 Yahoo Finance，经 `yfinance` 获取。`INR=X`、`EURINR=X`、`GBPINR=X`、`JPYINR=X` 的日收盘分别对应 UUP、FXE、FXB、FXY。BIL 提供美国交易日历和超额 Sharpe 的短债收益基准。每个原始日表在 `data_cache/` 保留一份带抓取时间的 CSV。 [Yahoo Finance](https://finance.yahoo.com/)
- 拉取自 2009-01-01 起的历史作预热。回测为 2011-01-03 至 2025-12-31，样本内截至 2018-12-31，样本外自 2019 年首个交易日开始。组合跨区间连续运行。基准为同四只外汇基金在每月首个交易日开盘等权再平衡，采用同样的成交成本。
- 每月首个美国交易日开盘成交，信号在前一美国交易日收盘形成。为给外汇日线日期和时区差异留出余量，信号仅使用至少再早一个美国交易日的汇率日线，最新报价距离该数据截止日超过 7 个日历日则该货币不入选。使用每条汇率自己的有效观测，保留零收益，不填造节假日报价。
- 用开盘价和开盘前已有仓位定量，先卖后买。单边交易成本 5 bp、单边滑点 5 bp，买入按可用现金和全部费用同比例缩减。使用分数单位，剩余现金零息，按收盘估值。回测期末按收盘估值，未强制平仓。
- 外汇信号使用未经股息调整的即期收盘。基金使用 Yahoo 已按拆分统一单位的 OHLC，并用当日除息额与前一日收盘构造向前累积的总回报调整系数，系数同乘开盘与收盘。成交数量用复权开盘计算，估值用复权收盘。BIL 的日度总回报仅用于事后计算超额 Sharpe。
- 指标按每年 252 个交易日年化。换手率为买卖名义金额之和除以成交前组合价值，再将日均值年化。交易次数按每个基金的每笔买入或卖出计算。超额 Sharpe 使用组合与 BIL 的每日收益差。

## 稳健性与前视自查

`PARAM_COMBOS_TRIED: 7`。一组预定默认参数用于正式 `RESULTS_JSON`。六个样本内对照各只改变一项，分别是 315 和 441 个观测的 DFA 回溯窗口、0.45 和 0.55 的 `h(2)` 阈值、15 bp 的单边滑点，以及取消 DFA 筛选的纯动量。比较结果由脚本打印，不参与默认参数选择。基准是单独的参照组合。

自查覆盖信号截止日至成交日期的顺序、FX 日线的额外可用性延迟、拆分与除息的价格口径和样本内外隔离。DFA 每次仅拟合可用回溯窗，稳健性计算只读取截至样本内末日的切片。数量计算只使用开盘和此前信息，收盘仅参与当日估值和历史信号。拆分统一的比例会同时作用在价格与对应单位上，除息因子只用当期和过去的信息。

在本目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。

## 已知缺陷与局限

- 无独立非作者审查
- 资产池事后固定在四只存续基金，忽略历史上撤销、合并或没有可用数据的产品，存在存续与可得性偏差。样本外是事后划分的时间段，缺少实时实盘前瞻检验。
- 代理基金以美元计价，无法等同于相对 INR 持有外币。UUP 是美元指数期货组合，含多货币敞口及滚动收益。跟踪偏差、产品费用、利息、市场时段和印度汇率制度可能改变信号和收益关系。
- 短窗 `h(2)` 受尺度、厚尾、离群值、报价质量和结构变化影响。它是描述性估计，阈值未做逐窗口显著性检验。省略了论文的高阶指数、谱宽、洗牌、相位随机化和 RBI 原始样本复算。论文没有检验该投资规则。
- Yahoo 历史日线和公司行动可能修订，缓存是下载时的快照，未提供历史时点版本。FX 日线的可用性根据日期与缓冲估计，历史精确发布时间未记录。节假日及不同货币使用的有效观测间距可能不同。原始报价中保留了 2012 年 1 月底 USD/INR 等序列的大幅来回跳变和重复收盘，这类报价异常可能影响滚动估计。
- 以公开开盘价加固定成本模拟成交，忽略成交量、开盘竞价队列、市场冲击、税费和分数单位限制。总回报价格近似除息再投资，未模拟分配款到账时差。先卖后买假定卖出款可以在同场次使用，闲置现金按零息计算。

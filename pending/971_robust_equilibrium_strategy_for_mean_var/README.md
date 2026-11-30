# 971 鲁棒均衡均值–方差配置

JOB-20261125-quant-strategy-burn，候选 C368。研究状态为已回测，待审。

## 论文与策略

**Robust Equilibrium Strategy for Mean-Variance Portfolio Selection**，Mengge Li, Shuaijie Qian, Chao Zhou，2023。原文采用 arXiv 非独占分发许可。[论文](https://arxiv.org/abs/2305.07166) · [全文 v2](https://arxiv.org/pdf/2305.07166) · [许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/license.html)

论文用连续时间局部偏离定义最坏市场情景与子博弈完美均衡，在参数不确定下处理终值均值–方差的时间不一致问题。第 3.1 节对无跳跃的终值对数收益给出闭式解，风险资产配置由最坏情景的协方差逆矩阵乘漂移，再乘 `1 / (1 + 2λ)`。第 3.2 节给出两资产的区间分析，说明相关性可以改变最坏情景，包含允许空头时的对冲。第 4 节扩展到跳跃和财富相关的风险厌恶。论文是理论研究，未提供实证数据、历史样本、交易成本设定或可复现回测。

本策略把第 3.1 节的无跳跃对数收益情形离散为月度单期极大极小问题。用 BIL 作现金等价物，按过去 252 个交易日的相对总回报估计年化漂移和协方差。对漂移构造边际 Student-t 区间，对波动率构造边际卡方区间，默认置信水平为 95%。纯多头的最坏漂移为区间下限。相关矩阵向全正相关方向移动 15%，再枚举波动率区间的端点，在每个候选组合上取最高组合方差。目标是最大化最坏漂移减去 `(0.5 + λ)` 倍的最坏方差，`λ = 2`。风险 ETF 权重非负、合计至多为 1，余下权重配置 BIL。全仓 BIL 是模型允许的结果。默认参数在运行前固定，区间与风险厌恶参数沿用论文的建模思路，具体数值和相关性压力属于本回测设定。

## 开源同类实现

- Riskfolio-Lib 的 Tutorial 11（BSD-3-Clause）演示用区间或椭球刻画均值和协方差的不确定性，比较单个历史样本上的最坏情景组合。借鉴把参数估计与最坏情景优化分开的做法，本实现改用滚动估计、分布区间与月度开盘成交。[GitHub Notebook](https://github.com/dcajasn/Riskfolio-Lib/blob/master/examples/Tutorial%2011%20-%20Worst%20Case%20Mean%20Variance%20Portfolio%20Optimization.ipynb)
- Riskfolio-Lib 的 `wc_optimization`（BSD-3-Clause）用凸优化处理最坏情景均值–方差效用，协方差箱体经半正定约束进入求解。本实现按论文的对数财富形式调整方差惩罚，使用边际波动率端点和相关性压力构造协方差情景，并用 SciPy 求解。参考了建模思路，代码独立编写。[求解器源码](https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/riskfolio/src/Portfolio.py) · [PyPI](https://pypi.org/project/riskfolio-lib/) · [BSD-3-Clause 许可证](https://raw.githubusercontent.com/dcajasn/Riskfolio-Lib/master/LICENSE.txt)
- 同论文复制包或作者代码未找到。检索式包括 `"2305.07166" github replication python`、`"Robust Equilibrium Strategy for Mean-Variance Portfolio Selection" code Mengge Li`、`worst case robust mean variance Riskfolio-Lib tutorial PyPI`、`robust portfolio mean variance allocation notebook QuantConnect Quantopian`。QuantConnect 的公开文档示例采用普通最大夏普均值–方差配置，仅用于筛查同类实现，示例许可未确定。[文档](https://www.quantconnect.com/docs/v2/writing-algorithms/historical-data/history-requests)
- yfinance 用于解析公开行情，许可 Apache-2.0。HTTP 客户端 curl_cffi 的许可为 MIT。[yfinance 许可证](https://github.com/ranaroussi/yfinance/blob/main/LICENSE.txt) · [curl_cffi 许可证](https://github.com/lexiforest/curl_cffi/blob/main/LICENSE)

## 数据与回测设置

- **数据**为 Yahoo Finance 的 SPY、QQQ、IWM、TLT 和 BIL 日线、股息及资本利得分配，由 yfinance 下载。BIL 的含分配日收益也用于超额夏普。原始表保存在 `data_cache/`，首行记录各文件实际获取时间。现金代理直接来自 BIL，每次调整 BIL 均计入成交和费用。[Yahoo Finance](https://finance.yahoo.com/)
- **日期**为 2007-06-01 至 2025-12-31，2009-01-02 起记入回测。样本内为 2009-01-02 至 2017-12-31，最后一个交易日为 2017-12-29。样本外自 2018-01-02 至 2025-12-31，延续样本内结束时的仓位和现金。
- **成交**发生在每月首个交易日开盘。默认信号取到前一个交易日收盘，数量由当日开盘价与开盘时已有资金确定。佣金 2 bps，滑点 3 bps，按每笔买卖名义本金扣除，并预留相应现金。允许零碎份额。除息分配归前一收盘持有人，当日收盘计入现金，之后可用于下次调仓。现金余额不得为负。
- **价格口径**使用 `auto_adjust=False` 下 Yahoo 已按拆分统一单位的开、收盘价及分配额。按相邻价格比率计算收益，分配额在除息日计入一次。拆分比例字段仅用于查核。`Adj Close` 保留在原始表中，模型与成交不读取它。
- **基准**为 SPY、QQQ、IWM、TLT 每月等权组合，采用相同开盘成交与费用规则。收益、波动和双边换手以小数输出。换手为累计每日成交额相对开盘资金的比例年化，交易笔数按发生有效变动的 ETF 计。

从本目录运行：

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视自查

`PARAM_COMBOS_TRIED: 4`。包括一组默认参数、样本内两组置信水平敏感性比较（90% 和 97.5%），以及样本内一组费用压力场景（佣金 4 bps，滑点 6 bps）。三个变体只计算样本内，正式 `RESULTS_JSON` 使用默认参数。

- **信号滞后**。交易日开盘调用的估计窗口止于前一交易日或更早。成交量使用开盘价格与开盘前已有的现金和仓位。当日收盘价与分配现金在成交之后用于估值。
- **数据可得时点**。信号仅包含 ETF 历史交易时段的已完成日线及已发生的除息。无宏观数据发布日期或回填观测参与信号。
- **拆分与复权**。价格和分配使用一致的拆分单位，采用相邻日期的比率。检查了 BIL 的拆分记录及该日相邻价格连续性。
- **样本隔离**。窗口逐期滚动，样本外沿用固定参数，收益统计按交易日期切分。稳健性变体在分割日终止。

## 已知缺陷与局限

- 无独立非作者审查
- 固定 ETF 池是事后选定的存续基金样本。SPY 与 QQQ 持仓重合且权益敞口高度相关，TLT 集中于长久期美债。BIL 仍有利率与价格波动。
- 样本内外切分是回溯设计，未经过真正的前瞻运行。名义置信水平是边际区间，未校正多资产同时覆盖。收益的厚尾、波动聚类和相关性变化会影响区间可靠性，固定相关性压力不能涵盖所有市场状态。
- 该月度约束近似未求解原文连续时间 PDE，未复现其动态均衡、空头对冲、跳跃过程、财富相关风险厌恶或终值财富的独立模型。论文未提供可比的实证结果。[论文](https://arxiv.org/abs/2305.07166)
- 用整批调仓的每日开盘价和固定滑点模拟执行，允许零碎份额。模型未计入盘口深度、市场冲击、税收、交收、真实派息日及现金到账延迟，也未给闲置现金计息。开盘价上的即时估值与成交假定可能低估实施摩擦。
- Yahoo 当前快照可修订历史价格、拆分和分配记录，缺少逐日原始版本。日线无法重现开盘逐笔撮合，分配在除息日收盘计入现金是简化。[行情来源](https://finance.yahoo.com/)


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

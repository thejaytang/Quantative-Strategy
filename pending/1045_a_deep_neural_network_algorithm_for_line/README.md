# 1045_ a_deep_neural_network_algorithm_for_line

已回测，待审查。仅供研究。

## 思路与论文

在美国行业 ETF 之间做只多配置。模型利用行业间的时变协方差控制风险，并在风险集中于少数共同方向时，提高模型对换手的惩罚。每次优化可以保留现金。

A Deep Neural Network Algorithm for Linear-Quadratic Portfolio Optimization with MGARCH and Small Transaction Costs，Andrew Papanicolaou, Hao Fu, Prashanth Krishnamurthy, Farshad Khorrami，2023。arXiv 版本采用非独占分发许可。[论文](https://arxiv.org/abs/2301.10869) · [全文](https://arxiv.org/pdf/2301.10869)

论文第 4 节用 2010–2019 年 Yahoo Finance 的 11 只行业 ETF 复权收盘价，以约五年的重叠窗口拟合 MGARCH，再用模型生成合成训练路径。算法 1 采用四层、每层 400 个单元的 Tanh 网络估计小交易成本一阶项的条件期望。历史测试使用各训练窗口后的六个月。论文指出合成路径平均会减弱偶然波动，真实样本外则更短且存在模型错设与市场状态变化。

本实现以论文式（4）及 δ=0 的式（22）为出发点。用 252 个交易日的样本均值和协方差作为锚，将均值向行业横截面均值收缩，并用标量 BEKK 递推估计下一期协方差。条件数相对滚动锚的比率经上下限约束后，乘到以权重计的二次换手惩罚上。优化使用年化均值和协方差，约束各行业权重在 0% 至 25% 之间且总和不超过 100%。参数在配置中事先固定。回测持续配置同一笔初始资金，模型采用单期目标和实际成交基点模拟费用。论文的全矩阵估计、特征组合均值、合成训练、神经网络不动点和高阶展开均未复现。

## 开源同类实现

按完整标题、`2301.10869`、`3245570`、`Papanicolaou Fu MGARCH neural network portfolio code replication` 检索作者资料与 GitHub，未找到论文官方代码或同论文复现。另查 `DCC GARCH portfolio transaction costs`、`mgarch`、`cvxportfolio`、`Quantopian Markowitz` 和 `QuantConnect mean variance ETF`。以下参考均只阅读，策略代码为独立实现。

- `mgarch`（仓库 LICENSE 为 MIT，项目说明标为 AFL-3.0，两处不一致）。阅读其两阶段 DCC-GARCH 拟合与预测。借鉴了将协方差状态与配置规则分开的做法。本实现采用论文同族的标量 BEKK 递推，逐次使用当时已观察的窗口。[GitHub](https://github.com/srivastavaprashant/mgarch) · [源码](https://raw.githubusercontent.com/srivastavaprashant/mgarch/master/mgarch/mgarch.py) · [PyPI](https://pypi.org/project/mgarch/)
- Cvxportfolio（GPL-3.0-or-later 源码，PyPI 标为 GPLv3）。阅读其优化接口及自融资和费用扣减实现。本实现以长仓现金约束、开盘先卖后买与统一缩减买入来落实预算，并将换手正则与成交费用分别建模。[GitHub](https://github.com/cvxgrp/cvxportfolio) · [模拟器](https://raw.githubusercontent.com/cvxgrp/cvxportfolio/master/cvxportfolio/simulator.py) · [PyPI](https://pypi.org/project/cvxportfolio/)
- `ramith001/portfolio_optimization`（仓库未发现明确许可证）。其公开教程用滚动 DCC-GARCH 协方差比较含成本的配置。本实现使用周度信号、标量递推和次日开盘逐笔结算。[教程与仓库](https://github.com/ramith001/portfolio_optimization) · [源码](https://raw.githubusercontent.com/ramith001/portfolio_optimization/main/portfolio_utils.py)
- Quantopian Markowitz 研究笔记（仓库未发现明确许可证）。仅作经典均值–方差方案的参考。[研究笔记](https://github.com/quantopian/research_public/blob/master/research/Markowitz-Quantopian-Research.ipynb)
- QuantConnect 的经典资产配置帖子（帖子未标明许可证）。仅阅读其历史窗口与调仓频率的说明。[教程](https://www.quantconnect.com/forum/discussion/3216/classical-asset-allocation-with-mean-variance-optimization/p1)
- yfinance 缓存文档（Apache-2.0）。通过其公开 API 把下载期间的临时缓存限制在本目录。[缓存文档](https://github.com/ranaroussi/yfinance/blob/main/doc/source/advanced/caching.rst)

## 数据、样本与执行

- 数据来自 [Yahoo Finance](https://finance.yahoo.com/) 的公开 yfinance 日线。行业池沿用论文的 IYR、XLB、XLE、XLF、XLI、XLK、XLP、XLU、XLV、XLY、VOX。SPY 为同期买入持有基准，BIL 的日总回报用于超额 Sharpe，两者均不进入策略信号。原始下载表以带 UTC 抓取时间首行的 CSV 保存在 `data_cache/`。固定日期及标的对应同一快照，后续运行读取该快照。
- 下载范围为 2010-01-01 至 2025-12-31（含末日）。前两年预热。IS 为 2012-01-01 至 2019-12-31，OOS 为 2020-01-01 至 2025-12-31，各以实际交易日计。两段连续模拟，跨界延续现金、持仓和已产生的信号。
- 默认每周首个交易日收盘后生成信号，下一交易日以开盘价模拟成交。开盘按目标权重与当时组合价值算数量。先卖后买，扣除每边 2 bps 费用与 3 bps 滑点；买入按可用现金同比缩减。SPY 在样本首日开盘买入，费用和滑点相同，之后持有。换手为相对开盘组合价值的买卖名义金额之和，按交易日年化。成交笔数以每只 ETF 每次净买卖分别计。
- 使用 Yahoo 拆分调整口径的开盘和收盘价（`auto_adjust=False`）。信号用含现金分派的收盘到收盘回报。既有头寸的分派于除息日收盘计入现金，现金利率为零。[Yahoo 价格口径示例](https://finance.yahoo.com/quote/XLF/history/)

## 运行与稳健性

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

`PARAM_COMBOS_TRIED: 5`，包括默认配置和四项仅在 IS 运行的单项检验。二次换手惩罚取默认值的一半和两倍，协方差及均值窗口改为 315 个交易日，或将成本及滑点同时加倍。最后一行 `RESULTS_JSON` 使用默认配置。SPY 是固定对照。

## 前视偏差自检

- 信号滞后：每个信号的滚动窗口截止信号日收盘，至少下一交易日开盘执行。成交数量不依赖成交日收盘价，收盘只用于估值、分派入账和生成新信号。
- 数据可用时点：没有宏观或财报输入。使用已结束的日线和已到除息日的现金分派，BIL 同日回报只在事后计算指标。
- 拆分与分派：信号与模拟使用同口径价格及分派的相对比值。未来拆分对拆分前价格和分派的共同缩放在比值中抵消。现金分派不补到除息日前的现金。
- IS/OOS：参数在配置中固定，OOS 中只按当时已有的历史更新滚动估计。稳健性切片截止 2019-12-31，结果不用于挑选默认组合。
- 在默认配置下，切去 OOS 数据后，IS 的每日回报、换手和成交笔数逐日一致。将首次成交日收盘价变动后，该次开盘成交的输入与目标权重保持一致。逐次检查开盘交易的费用与现金，确认均满足资金约束。

## 已知缺陷与局限

- 无独立非作者审查
- 论文行业池是固定的事后选择。仅涵盖有连续历史且存续的 ETF，未纳入清盘产品、当时可选全集及行业指数分类变化。结论受幸存者偏差影响。
- 历史 IS/OOS 边界是回顾性设定。未做事前登记或独立前瞻测试。模型只有单条美国股票市场历史，行业相关性在压力期可能大幅上升，滚动均值对窗口和市场状态较敏感。
- 标量 BEKK 让所有行业共用冲击和持续性系数。均值收缩、风险厌恶、应力上限和仓位约束均为本实现的设定。本文未复现原论文的合成训练、历史折叠、全矩阵 MGARCH、特征组合、强化学习、神经网络一阶修正或其收敛结论。[原论文](https://arxiv.org/abs/2301.10869)
- 模拟按开盘价和固定滑点成交，允许小数份额并假设所有卖出所得可立即用于买入。未建模实际集合竞价、排队、容量、非线性冲击、税费和结算限制。现金不计息，分派在除息日收盘即可使用，早于实际派付日。
- Yahoo 数据可能补录或修订，尤其是历史现金分派、拆分和特殊公司行动。快照不是当时的逐日存档，特殊行动若被遗漏或处理不一致会影响回报。SPY 的分派留作现金，BIL 包含基金费用和短久期波动。

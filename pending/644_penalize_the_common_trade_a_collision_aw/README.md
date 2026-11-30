# 644｜共同主成分惩罚的跨资产动量

研究状态为待审。运行命令如下。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 论文与策略

Penalize the Common Trade: A Collision-Aware Layer for Learned Portfolios。Eric Benhamou, Jean-Jacques Ohana, Beatrice Guez, Ethan Setrouk, Chamyl Saadi, Thomas Jacquot，2026。 [arXiv 摘要](https://arxiv.org/abs/2611.03453) · [原文 v1](https://arxiv.org/html/2611.03453v1)

论文用线性价格冲击博弈说明，多个投资者若沿同一方向集中买卖，个体决策可能忽视共同交易给其他投资者带来的冲击。其跨资产实证把滚动收益协方差的首个特征向量视为共同波动代理。每个完整交易周收盘后，分别对过去 52 周累计动量和过去 104 周周收益样本协方差的 PC1 绝对载荷作当期截面标准化。评分为动量标准分减去 `0.75 × PC1 载荷标准分`，按配置中的资产顺序打破并列，等权持有排名最高的三只 ETF。采用论文第 4–5 节的实证排序规则与参数。对照组沿用同一流程并将惩罚系数设为零。

原文使用 2006 年起的冻结复权收盘价、2012 年 1 月至 2026 年 7 月的完整周及周五收盘到收盘口径。本实现重新下载公开日线，改为下一交易日开盘成交并按日收盘计值。超额收益参照由论文的 SHY 改为 BIL。研究范围为价格信号层，价格冲击博弈、资金流与机构持仓归因、随机置换和配对区块自助法均留在原文的分析范围。论文报告的回撤改善区间跨越零，主要惩罚系数也未经预注册。

## 开源同类实现

- 论文官方复现代码或同题第三方包为 `none found`。检查了 arXiv v1 正文、源文件归档、GitHub 仓库搜索、PyPI 和公开研究笔记。检索词包括 `"Penalize the Common Trade" "Collision-Aware" Benhamou github code`、`"2611.03453" replication`、`PCA portfolio common factor penalty cvxportfolio PyPI` 和 `QuantConnect Quantopian PCA portfolio notebook`。 [arXiv 源文件](https://arxiv.org/src/2611.03453v1)
- QuantConnect Research 的 PCA 笔记（Apache-2.0）展示在训练切片估计 PCA、将主成分输入预测模型及对齐下一期标签的做法。这里独立实现滚动样本协方差分解，并将绝对载荷用于多头资产评分。相关教程也用绝对载荷衡量资产对主成分的参与度，并将其用于筛选配对。 [QuantConnect 笔记](https://github.com/QuantConnect/Research/blob/master/Research2Production/Python/06%20Principle%20Compenent%20Analysis.ipynb) · [PCA 教程](https://www.quantconnect.com/docs/v2/research-environment/applying-research/pca-and-pairs-trading)
- Cvxportfolio（GPL-3.0-or-later）示例把历史协方差和交易摩擦显式纳入组合构建，并用回测按夏普选择超参数。这里独立实现论文的排序惩罚和自融资成本方程，预先固定主规格。两组参考只借鉴概念，代码自行编写。 [Cvxportfolio 示例](https://github.com/cvxgrp/cvxportfolio/blob/master/examples/market_neutral.py) · [PyPI](https://pypi.org/project/cvxportfolio/)

## 数据与执行

- 数据为 yfinance 公开日线和公司行动，缓存于 `data_cache/`。资产池为 SPY、QQQ、IWM、EFA、EEM、VNQ、IEF、TLT、GLD、DBC，覆盖权益、房地产、美国国债、黄金与广义商品。BIL 只用于计算超额收益夏普。固定资产池由论文事后选出，具有存续与资产池选择偏差。 [yfinance 文档](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html)
- 数据请求自 2009-01-01 开始预热。评估覆盖 2012-01-03 至 2026-07-24 的交易日。样本内至 2018-12-28，2018-12-31 起为样本外；组合状态跨边界连续。两个区间均落在原论文公开研究期内，样本外结果是历史时间切分。
- 每周以周五为周标签，使用该周最后一个交易日收盘信号。默认滞后一交易日，在下一交易日开盘以开盘价估值并计算调仓数量。每边成交额收取 8 bp 手续成本与 2 bp 滑点，合计沿用原文的 10 bp。滑点以等价现金扣减模拟。自融资方程统一求解买卖额与摩擦，允许碎股与现金尾差，现金与多头仓位均非负。
- Yahoo 的开盘和收盘字段已按拆股单位统一。现金分配采用除息日开盘在原 ETF 内无摩擦再投资的总回报口径，分配权归前收盘持有者。用当日开盘、除息分配和前收盘计算隔夜增长，用当日收盘与开盘计算日内增长。除息再投资是回报估值约定，Yahoo 数据未提供历史支付日或分配公告快照。

## 稳健性与时间顺序自查

- 共运行六个参数组合，包括论文主规格、零惩罚对照及四个样本内方案。样本内方案分别把惩罚系数改为 `0.50`、`1.00`，用 PC2 代替 PC1 作机制安慰剂，以及把手续费和滑点加倍。主规格在运行前按论文固定。稳健性分支输入截断于样本内截止日，不参加主规格选择。
- 信号窗口只接收截至信号日收盘可得的收益，截面标准化只用当天的资产值。开盘调仓在收盘估值之前执行。价格信号滞后一交易日，分配金额按除息日生效，依据上市 ETF 除息条款在除息日前公布的惯例。模拟不使用宏观数据、持仓披露或其他需要公告滞后的特征。
- 拆股已由 Yahoo 的统一价格及分配单位处理，脚本只用相邻同单位比值，不重复乘拆股因子。现金分配调整从除息日向前滚动形成总回报。市场数据快照可能含供应商事后修订。代码对比完整回测的样本内逐日序列与同规格截断回测，检查已实现收益和成交是否随样本外数据改变。

## 风险与指标口径

PC1 也可能代表股债相关性、久期或其他宏观共同风险。特征值间距缩小时载荷易旋转，绝对值惩罚也会压低可能具有对冲价值的资产评分。集中持有三种资产使排名边界、隔夜跳空和交易规模成为风险来源。固定摩擦未建模流动性、冲击或容量。持仓按日收盘估值，未捕捉盘中回撤。BIL 是短债 ETF，含自身价格波动和费用。

收益、波动率与换手年化采用每年 252 个交易日。普通夏普以零利率为基线，超额夏普用组合收益减同期 BIL 总回报。换手为买卖双边成交额除以成交前组合价值后年化，交易数按有实际成交量的 ETF 与日期计数。分段回撤以该段起始价值作为初始峰值，期末按市值计值。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

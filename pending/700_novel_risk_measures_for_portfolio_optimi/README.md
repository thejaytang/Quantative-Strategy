# 700_novel_risk_measures_for_portfolio_optimi

研究用途，待审。

## 论文与策略

Biswarup Chakraborty，2025，*Novel Risk Measures for Portfolio Optimization Using Equal-Correlation Portfolio Strategy*。 [arXiv 摘要](https://arxiv.org/abs/2508.03704) · [论文全文](https://arxiv.org/html/2508.03704v1)

论文用 yfinance 获取约 350 只标普 500 股票在 2009–2019 年的日线，用此前 6 或 12 个月的数据训练并在 2010–2019 年按月评估。每个训练窗口按 `1 − Spearman 相关系数` 做层次聚类，从各簇选出训练期夏普最高的股票，再以常相关目标收缩协方差。论文比较了与等相关解的权重距离、资产与组合相关性的方差等风险度量，并按上一年数据搜索超参数。其模型允许有限卖空和杠杆。原文未交代逐时点指数成分的取得方式，也未说明实际撮合时点和交易摩擦。 [论文第 2–5 节](https://arxiv.org/html/2508.03704v1)

本研究用固定的跨资产 ETF 池做类比，在每次调仓前用 252 个交易日的日收益，按平均连接法划分 8 簇，每簇取同期零无风险利率夏普最高的一只 ETF。样本协方差以固定 20% 向常相关矩阵收缩。用论文式 (3) 度量各入选资产与组合收益的相关系数方差，在权重非负、总和为一的约束下直接最小化。若论文式 (2) 给出的解析解满足做多约束，直接采用。否则用确定性的两组初始权重做数值求解。这里省略了 C1 的预期收益下限和原文的逐年参数搜索，聚类连接方式、收缩强度及资产池是本研究预先固定的实现选择。 [论文第 2.1、2.3、3、4 节](https://arxiv.org/html/2508.03704v1)

## 开源同类实现

- `akaraman29-lab/-equal-correlation-portfolio` 的公开脚本演示了论文式 (2) 和按月滚动估计。其线性解允许负权重，按日收益乘固定目标权重，没有显式开盘成交或费用。本研究以同一解析解检验长仓可行性，加入聚类、协方差收缩和逐日持仓漂移。该仓库未标示许可证，仅参考实现思路，代码独立编写。 [GitHub 仓库](https://github.com/akaraman29-lab/-equal-correlation-portfolio) · [Python 源码](https://github.com/akaraman29-lab/-equal-correlation-portfolio/blob/main/equal%20weight%20portfolio.py)
- `skfolio` 的 Maximum Diversification 教程（BSD-3-Clause）示范了按时间切分训练和测试、用同一资产池构造等权对照。教程最大化组合分散比并在训练集拟合一次，本研究按月重估论文的相关方差目标，使用统一开盘撮合和摩擦模型。仅参考思路，未复制源代码或使用教程数据。 [教程](https://skfolio.org/auto_examples/maximum_diversification/plot_1_maximum_diversification.html) · [PyPI 与许可证](https://pypi.org/project/skfolio/)
- 作者发布的复现包未找到（`none found`）。检索词包括论文完整标题、`2508.03704 Chakraborty code replication`、`equal correlation portfolio Python GitHub`，并检查了 GitHub、PyPI、QuantConnect、Quantopian 和论文链接。

## 数据、成交和样本

- 仅用 yfinance 公开日线。资产池包含九只早期美国行业 ETF、发达市场和新兴市场股票、美国房地产、中长久期美债和黄金 ETF。基金在预热期开始前已上市。等权基准覆盖同一资产池并按同一日程、摩擦和开盘规则调仓。BIL 的含分配日收益只用于计算超额夏普。 [yfinance](https://github.com/ranaroussi/yfinance)
- 数据预热从 2007-06-01 开始。回测从 2009-01-02 到 2025-12-31。样本内截至 2016-12-30，样本外自下一交易日 2017-01-03 至期末，持仓和应收分配跨越分界连续结转。运行命令为 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`，行情和抓取时间保存在本目录 `data_cache/`。
- 信号窗口止于月末最后一个交易日收盘，按默认延迟在下一个交易日开盘确定实际成交数量，使用开盘价和当时可用现金。先释放卖出所得，再按现金上限买入。每买入或卖出一笔，按开盘参考成交额分别扣 2 bp 费用和 3 bp 滑点。允许零碎份额，现金不计息，期末按收盘市值计量。
- yfinance 使用 `auto_adjust=False` 的拆分调整开盘和收盘价。信号的日收益在除息日将每份现金分配加回收盘价。组合按除息日前持有份额确认应收分配，计入组合价值，60 个日历日后才计入可用现金。该延迟为付款时间的保守模型假设。 [Yahoo 价格调整口径](https://help.yahoo.com/kb/SLN28256.html)
- 波动率、夏普和换手率按每年 252 个交易日年化，复合收益率使用首尾日期的日历年化。超额夏普以逐日策略收益减去 BIL 收益计算。换手率分子为买卖参考成交额之和，分母为成交前开盘组合价值。交易笔数按每个标的的实际模拟买卖计数。

## 稳健性与前视自检

- `PARAM_COMBOS_TRIED: 6`。默认组合加五组样本内单变量检验。窗口分别取 210 和 294 个交易日，收缩强度分别取 10% 和 30%，另用每边 10 bp 费用与 15 bp 滑点做压力测试。等权基准是独立对照。正式结果始终使用配置中的预设参数。
- 信号滞后已逐笔检查。信号窗口止于成交日前的收盘，成交数量只看当日开盘及此前的可用现金和头寸。数据可得性方面，仅使用交易所日线和除息日已生效的分配，无财报或宏观发布日期输入。拆分在开盘、收盘和分配金额上使用一致单位；同一资产在未来拆分前的统一单位缩放不改变历史收益比率或交易金额。每个调参变体只运行样本内数据，样本外继续按历史窗口估计权重。

## 风险

固定资产池减少用当前个股成分回填历史的偏差，但保留了 ETF 存续和研究者选择偏差。聚类结果、簇内夏普排序和相关性估计均可能在市场结构切换时失效。纯相关性方差目标可能形成高权重集中，分式目标的数值解也可能受局部最优影响。分配付款延迟、开盘流动性、税费和冲击成本均为模型简化，Yahoo 历史数据可能有修订。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

# 969 — 稀疏标普 500 指数跟踪

## 研究来源与实现

FDR-Controlled Portfolio Optimization for Sparse Financial Index Tracking。Jasin Machkour, Daniel P. Palomar, Michael Muma，2024 年 arXiv 预印本。预印本采用 arXiv 永久非独占分发许可。 [原论文](https://arxiv.org/abs/2401.15139)

论文用 2003-01-01 至 2023-09-29 的标普 500 指数与成分股日收益，整段剔除缺失后剩 390 只股票，以 60 个交易日为一组滚动训练及测试。原文未注明行情供应商。其 T-Rex+DA+NN 在 LARS 路径上引入随机虚拟变量，按虚拟变量入选数截取路径，用重叠的相关性近邻组修正真实变量的入选频率。在估计错误发现比例（FDP）满足条件的集合上，求解非负、权重之和为一的岭正则跟踪误差最小化问题。 [论文第 II–IV 节](https://arxiv.org/html/2401.15139v2)

本实验用两个系列的 18 只美国行业 ETF 追踪 SPY。每隔 60 个交易日，使用截至信号日收盘的 60 个日收益，逐窗口中心化并缩放预测变量。运行 64 条带高斯虚拟变量的正交匹配追踪（OMP）路径，每步加入与当前残差绝对相关性最大的变量，并更新最小二乘残差。虚拟变量数固定为资产数的 4 倍，最多考察前 5 次虚拟变量入选。按论文的近邻惩罚和 FDP 估计式，搜索绝对相关性阈值 0 至 1（步长 0.01）及调整后入选频率给出的投票阈值。保留估计 FDP 不超过 0.30 的变量数最多的集合，同样大小时取估计 FDP 较低者，随后按论文的长仓约束拟合权重。无符合条件的集合时在下次开盘转为现金。主规格参数以 `config.yaml` 为准。

## 开源同类实现

- 作者的 TRexSelector R 实现（GPL-3.0-or-later）。阅读 `trex.R` 中的近邻分组、虚拟变量更新和投票校准。沿用论文的两阶段结构，独立用 NumPy 实现 OMP，固定虚拟变量数并限制截断数。开发阶段的样本内 LARS 路径有时无法在迭代上限内达到指定的虚拟变量入选数，因此最终使用每步增加一个变量的 OMP。 [作者仓库](https://github.com/jasinmachkour/TRexSelector) · [R 实现](https://raw.githubusercontent.com/jasinmachkour/TRexSelector/main/R/trex.R)
- Arnau Vilella 的 TRexSelector Python 移植（GPL-3.0）。阅读 `trex.py` 中的近邻和投票流程。本实验直接按论文公式向量化，并自行实现下一开盘成交和现金约束。 [Python 仓库](https://github.com/ArnauVilella/TRexSelector-python) · [Python 实现](https://raw.githubusercontent.com/ArnauVilella/TRexSelector-python/main/trexselector/trex.py) · [PyPI 旧版](https://pypi.org/project/trexselector/0.6.14/)
- 作者维护的 C++、R 和 Python 后续版本（GPL-3.0-or-later）也提供依赖感知选择器。用于核对方法与软件版本，策略无此运行依赖。 [后续版本仓库](https://github.com/trexselector/TRexSelector) · [CRAN](https://cran.r-project.org/package=TRexSelector) · [PyPI](https://pypi.org/project/trexselector/1.0.0/)
- Palomar 团队的 `sparseIndexTracking`（GPL-3.0）是论文所用 ALAIT-ETE 对照方法。其优化器联合筛选与加权，本实验先用近邻投票筛选、再求解权重。 [对照方法](https://github.com/dppalomar/sparseIndexTracking)
- QuantConnect 的稀疏优化教程使用 ALAIT 类正则化和平台数据。页面代码许可未确认，仅供阅读。未找到 C366 的完整逐日成交复现。检索词包括 `2401.15139 replication`、`TRexSelector nearest neighbors Python PyPI`、`QuantConnect Quantopian sparse index tracking T-Rex`。 [稀疏优化教程](https://www.quantconnect.com/docs/v2/research-environment/applying-research/sparse-optimization)

以上实现均用于阅读及比较，代码和样本数据均由本实验独立实现或获取。

## 数据、时序与成交

- Yahoo Finance 免费日线，通过 yfinance（Apache-2.0）获取，使用 SPY、BIL 及 `config.yaml` 的行业 ETF。提前固定两个 ETF 系列中覆盖原九大行业的候选，开始回测时各基金已有历史。缓存保存 yfinance 返回表格的原始 CSV 序列化及下载时间。 [yfinance](https://github.com/ranaroussi/yfinance)
- 行情请求从 2008-06-01 起，回测期为 2009-01-02 至 2025-12-31。样本内截至 2016-12-30，样本外为 2017-01-03 至 2025-12-31。沿用滚动规则和仓位，切分处不重新注资。更改参数的稳健性变体仅使用样本内数据。
- 收盘信号滞后一个交易日，在下一交易日开盘执行。按当日开盘价和开盘前已有现金计算交易量。先卖后买，买入按可用现金等比例缩减。每边收取 2 bps 成本及 3 bps 滑点。按开盘名义金额扣减，允许零碎份额，现金无利息。SPY 基准在首个开盘以同等成本买入并持有，未投资的现金及分配留在现金中。
- 信号和 BIL 对照采用 Yahoo `Adj Close` 的相邻日比值。执行估值以 `auto_adjust=False` 的拆股调整 `Open` 和 `Close` 为基础，分配在除息日收盘记入现金，归属于前一收盘时的原持有份额。BIL 只用于事后超额夏普，不进入信号或现金余额。
- 换手率为买卖名义金额之和除以开盘交易前组合价值，再按每年 252 个交易日年化。每次实际买入或卖出的标的计一笔。另报相对 SPY 的年化跟踪误差。

## 稳健性与时序自查

`PARAM_COMBOS_TRIED: 4`。默认规格加三组样本内变体，分别将目标 FDR 改为 0.25、0.35，或将单边成本和滑点均加倍。主规格沿用论文的 0.30 阈值。风险指标与交易次数以本地运行输出为准。

信号训练数据止于信号日收盘，开盘成交函数只接收开盘估值、已有现金和较早生成的目标权重。同日收盘和分配仅用于后续估值。无财报或宏观发布数据。拆股调整的历史价格只在同一标的相邻日期取比值，避免使用未来事件改变的绝对价格水平。主规格全期与截断在样本内末日的结果做前缀一致性检查。样本外日期为事后划分，用于评估固定规则。

```sh
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 已知缺陷与局限

- 无独立非作者审查
- 固定且事后选定的 ETF 系列存在幸存者偏差及择池偏差，ETF 内部成分会变化。研究使用低维的 18 只 ETF，未重建历史成分股、退市样本及论文的 390 只股票。SPY 总收益与原文指数收益口径不同。
- OMP、有限次模拟、固定虚拟变量数、有限截断、跳过不稳定的 FDP 修正项，以及无法确认的 ETF 回归真支撑集，均限制了统计推论。0.30 是筛选阈值，实际误发现率未知。ETF 暴露高度重叠，行业漂移和集中风险可能放大跟踪误差。
- IS/OOS 边界和研究设计均为回顾性设定。保留滚动训练，有些样本外窗口还包含样本内数据。未重跑论文的其余选择器对照组。 [原论文](https://arxiv.org/abs/2401.15139)
- 开盘价加固定滑点与成本是简化成交模型。忽略部分成交、市场冲击、税务和结算限制。分配以除息日记入现金来近似实际支付，SPY 基准的分配不再投资，现金不计息。
- Yahoo 的历史价格与公司行动可能修订，再次下载观察到个别结果随数据变化。复跑时保留原始缓存以复用同一快照。缺少分配事件或复杂公司行动的错误会影响回测。BIL 的费用与价格波动使其只是短债收益代理。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

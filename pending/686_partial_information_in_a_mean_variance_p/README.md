# 686 部分信息下的均值–方差 ETF 配置

JOB-20261125-quant-strategy-burn。已回测，仅供研究，待 Gatekeeper 审查。

## 论文与思路

- 标题为 **Partial Information in a Mean-Variance Portfolio Selection Game**。
- 作者为 Yu-Jui Huang, Li-Hsien Sun。
- 年份为 2023（arXiv 首次提交）。阅读的是 2025 年修订的第 7 版。 [原文](https://arxiv.org/abs/2312.04045) · [论文全文](https://arxiv.org/pdf/2312.04045)

论文考虑有限期限内多位投资者持有一只波动率恒定的风险资产和一个无风险资产。投资者依据相对平均财富的终值目标作决策，均值–方差目标产生时间不一致。第 3、4 节把未知漂移设为两个可能值，分别研究固定未知值与连续时间马尔可夫切换。后验概率只依赖已观测价格。式 (3.27) 通过退化柯西问题确定后续投资机会价值，式 (3.39) 用后验漂移计算近视需求，再用后验与收益的共同冲击构造跨期对冲。第 5 节使用十位投资者、期限为 10 的模拟场景。图 1 至 3 比较代表性路径，图 4 另以 100 条模拟路径构造预警阈值分布。原文未指定真实市场样本、样本内外区间、数据供应商或成交规则。固定波动率、已知状态模型与单一风险资产限制了实证外推。作者将相对考核造成下行强化的进一步理论刻画留作后续研究。 [论文第 2–5 节](https://arxiv.org/pdf/2312.04045)

策略保留从价格递推漂移、近视配置和对冲更新风险三部分。把二状态后验换成线性高斯模型，每只风险 ETF 有一个标量隐藏漂移，通过联合卡尔曼滤波保留观测噪声的跨资产相关性。使用单投资者长仓权重、离散交易日和可投资的短债代理。相对考核、多人纳什均衡和原文 PDE 求解均省略。

## 开源同类实现

论文专用代码与复现包为 none found。检索了 arXiv、期刊、作者主页、GitHub、RePEc、QuantConnect／Quantopian 和 PyPI。检索词包括 `"2312.04045" github code replication`、`"Partial Information in a Mean-Variance Portfolio Selection Game" Huang Sun paper code`、`Kalman filter expected returns portfolio allocation covariance Python`、`Quantopian portfolio Kalman` 和 `PyPI pykalman cvxportfolio`。 [作者研究页](https://sites.google.com/site/yjhresearch/research) · [期刊页面](https://doi.org/10.1111/mafi.70013) · [RePEc](https://ideas.repec.org/p/arx/papers/2312.04045.html)

- 阅读了 pykalman 的 `filter_update`、预测及校正过程。采用过滤递推的数学思路，在每个信号日前的窗口中独立实现联合更新，观测量为 ETF 超额收益。论文的原始滤波对象是二状态概率。本策略也避免使用平滑器和全序列 EM。 [pykalman 源码，BSD-3-Clause](https://github.com/pykalman/pykalman/blob/main/pykalman/standard.py) · [PyPI](https://pypi.org/project/pykalman/)
- 阅读了 Cvxportfolio 的 `hello_world.py` 示例。参考其将历史预测、风险模型与成交模拟作为不同步骤的做法。该示例使用移动平均预测和单期优化。本策略改用隐藏漂移、跨期对冲修正、长仓约束与下一交易日开盘执行。 [Cvxportfolio 示例，GPL-3.0-or-later](https://github.com/cvxgrp/cvxportfolio/blob/master/examples/paper_examples/hello_world.py)
- QuantConnect 的教程展示如何在线更新价差状态。价差套利的状态、信号和成交逻辑均未沿用。上述项目仅作方法参考，策略独立编写。 [QuantConnect 研究教程](https://www.quantconnect.com/docs/v2/research-environment/applying-research/kalman-filters-and-stat-arb)

## 模型与配置

信号日使用最近 252 个交易日的收盘总回报减同期 BIL 收益，计算 20% 对角收缩观测协方差。隐藏漂移向固定先验回归，其半衰期为 63 个交易日。按论文模拟的等概率两种漂移和固定利率，用 6% 作为各资产年化超额漂移的共同先验中心，用 9 个百分点作为稳态漂移标准差。风险厌恶系数固定为 8，接近图 2 的设定。其余数值是事前指定的 ETF 回测设定。

以 \(m\) 表示递推后对成交日收益的条件均值，\(S\) 表示预测收益协方差，\(B\) 表示收益创新与下一期漂移预测创新的交叉协方差。借鉴式 (3.27)，将状态均值转移减去 \(BS^{-1}m\)，在固定 \(S\) 和 \(B\) 的高斯模型下计算未来 63 个交易日的机会价值 \(C=\sum \mathbb{E}[m_h^\top S^{-1}m_h]/\gamma\) 对当前 \(m\) 的梯度。用 \(m-\gamma B\nabla C\) 作为优化分数，协方差惩罚为 \(\gamma w^\top Sw/2\)。各风险 ETF 权重介于 0% 和 60%，合计至多 100%，剩余分配给 BIL。基准每月等权持有四只风险 ETF，采用相同成交时钟及摩擦。

## 数据与执行

- SPY、QQQ、TLT、GLD 和 BIL 的美国日线与公司行动来自免费 yfinance。BIL 的滞后收盘总回报是短债代理，替代候选建议的 FRED DTB3，避免依赖宏观历史版本，并使剩余权重对应实际基金。BIL 也用于 `sharpe_excess`。 [yfinance 日线接口](https://ranaroussi.github.io/yfinance/reference/api/yfinance.Ticker.history.html)
- 预热从 2008-11-01 开始请求数据。回测 2010-01-04 至 2025-12-31。IS 截至 2019-12-31，之后首个交易日起为 OOS，延续同一组合和窗口。OOS 是历史留出区间，部分年份早于论文发表。
- 默认于每月最后一个交易日收盘后计算权重，下一个交易日开盘定量并成交。用开盘价和现金计算卖出及买入，先卖后买，按比例缩减超出可用金额的买入。单边手续费 2 bps，滑点 3 bps，均按成交金额扣除。允许碎股，现金不计息。换手为开盘前组合价值归一化的双边成交额，再按 252 个交易日年化。每只 ETF 每次有效买入或卖出各计一笔。
- 使用 yfinance `auto_adjust=False` 的拆分调整开盘、收盘及现金分配。信号用 `(收盘价 + 当日分配) / 前收盘价 − 1`。组合在除权日收盘把分配计入前收盘持有份额对应的现金，除权日开盘成交不能使用这笔现金。此模型近似分配收款时间。开盘成交量基于拆分尺度的份额，乘以同尺度开盘价得到实际模拟成交金额。 [yfinance 历史行情实现](https://github.com/ranaroussi/yfinance/blob/main/yfinance/scrapers/history.py)

## 前视自查与稳健性

- 信号滞后与数据可得性。股价和 BIL 收益仅使用信号日及更早已收盘行情。股息和资本利得分配只在对应除权日进入信号或估值。成交时只读开盘价格和此前可用现金，当日收盘价用于事后估值。
- 拆分与调整。行情和分配使用一致的拆分尺度，同一 ETF 历史价格及分配整体按同一比例变动时，收益、目标权重、成交金额和组合价值均保持一致。分配独立入账一次。
- 样本内外。所有估计使用向后滚动窗口，固定参数贯穿 IS 和 OOS。脚本使用截断数据单独重跑默认 IS，并核对其逐日结果与全期 IS 前缀相同。
- 复查时扰动了成交日的收盘价和分配，以及双日滞后时介于信号和成交间的收盘价。对应开盘权重和份额保持一致。也核对了除权日开盘新增份额的分配资格、拆分尺度不变性、费用和现金约束。
- `PARAM_COMBOS_TRIED: 8`。默认组合计一次。其余组合只在 IS 运行，分别比较漂移半衰期 42 和 84 个交易日、对冲期限 42 和 84 个交易日、关闭对冲、延至第二个交易日开盘成交，以及手续费和滑点同时翻倍。基准固定，仅用于比较。

## 风险与复现

固定名单事后选自仍存续的 ETF，存在品种选择和幸存者偏差。SPY 与 QQQ 的成分重叠，利率、股债相关性与黄金回报可能同时发生结构变化。状态均值、协方差和对冲项都依赖简化的模型。BIL 有净值波动及基金费用。Yahoo 历史行情和行动记录可能更正，开盘参考价、固定摩擦、分配入账时间和碎股均为模拟假设。

在本目录运行以下命令。首次下载所得的快照存入 `data_cache/`。脚本打印快照时间、稳健性结果、默认样本内外结果和基准，最后一行为 `RESULTS_JSON`。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

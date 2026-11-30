# 926_ constrained_max_drawdown_a_fast_and_robu

已回测，待审查（新策略）。使用公开 ETF 行情做跨资产配置研究。

## 论文与策略

Albert Dorador（2024），*Constrained Max Drawdown: a Fast and Robust Portfolio Optimization Approach*。论文许可为 CC BY-NC-SA 4.0。[arXiv 原文](https://arxiv.org/abs/2401.02601)

原文第 2.5 节模型 5 用辅助变量把窗口内最差单日收益最大化写成线性规划。第 2.6 节模型 6 再规定持有的标的至少配置 5%，单标的最多配置 50%，并要求组合预期日收益达到门槛。原文用 Yahoo Finance 上约 400 只标普 500 股票，2020 年 2 月 1 日至 5 月 1 日训练、5 月 2 日至 8 月 1 日测试，并用 Gurobi 比较求解速度、用随机扰动比较权重稳定性。原文的优化目标是最差单日收益。本文把 `max_drawdown` 作为另外一个事后指标，按复利曲线从峰值到谷值计算。

本实现保留模型 6 的单日目标、纯多头、满投资及 5%–50% 入选权重限制。SciPy/HiGHS 的半连续变量直接表示权重为 0 或落在该区间。正常持有期间权重随价格漂移。每月以到信号日为止的 252 个交易日日总回报为情景，窗口内横截面等权组合的平均日收益为本次收益门槛。这个门槛由本实现预先定义，等权目标满足权重限制，负收益窗口也能求解。研究用八只 ETF、逐月滚动和独立的成交模型替换了原文的股票样本和一次性训练测试。

## 开源同类实现

- Riskfolio-Lib（BSD-3-Clause）的 `WR` 用辅助变量限制每个情景的损失，另设 `MDD` 实现多日累计回撤。由此交叉核对了原文单日目标的含义。本实现用 SciPy 求解半连续模型，另行实现开盘成交和样本外推进。[GitHub 源码](https://github.com/dcajasn/Riskfolio-Lib/blob/master/riskfolio/src/Portfolio.py) · [许可证](https://github.com/dcajasn/Riskfolio-Lib/blob/master/LICENSE.txt) · [PyPI](https://pypi.org/project/riskfolio-lib/)
- NMOF（GPL-3.0-only）的 `maxMinR` 由情景矩阵构造最差情景约束，并可用各资产的情景平均值设最低收益。其线性规划分支没有启用单资产权重参数，本实现增加论文的半连续约束和随窗口更新的等权收益门槛。[GitHub 源码](https://github.com/cran/NMOF/blob/master/R/portfolio.R#L620) · [CRAN 许可与文档](https://cloud.r-project.org/web/packages/NMOF/index.html)
- 查找原论文的作者代码、复现包和教程未找到公开实现。搜索词包括 `2401.02601 github Albert Dorador replication code`、`Constrained Max Drawdown Dorador QuantConnect Quantopian notebook`、`Riskfolio WR minimax PyPI` 和 `NMOF maxMinR source`。作者页及 Papers With Backtest 条目用于查找复现入口，均未标示公开代码许可证。[作者页面](https://adc-trust-ai.github.io/publications/2024-01-05-MaxDrawdown) · [Papers With Backtest 目录](https://paperswithbacktest.com/strategies/constrained-max-drawdown-a-fast-and-robust-portfolio-optimization-approach)

以上源码仅用于理解和交叉检查，策略和执行代码均为独立实现。

## 数据、执行与复现

- 数据仅来自 Yahoo Finance，经 `yfinance` 下载日线和公司行动。资产池为 SPY（美国股票）、EFA（发达市场股票）、EEM（新兴市场股票）、IEF（中期美国国债）、TLT（长期美国国债）、LQD（投资级公司债）、GLD（黄金）和 VNQ（美国房地产）。SPY 买入持有作为基准，BIL 日总回报作为超额 Sharpe 的参考。缓存为 `data_cache/` 下的原始下载表 CSV，首行记录 UTC 抓取时间。[Yahoo Finance](https://finance.yahoo.com/)
- 行情从 2007-06-01 起加载，回测覆盖 2009-01-02 至 2025-12-31 的交易日。样本内（IS）截至 2018-12-31，样本外（OOS）从下一交易日开始。OOS 连续继承仓位和现金，滚动信息集只随时间向前推进。
- 每月第一个交易日开盘执行，用前一交易日收盘及之前的资料计算目标。使用当日开盘价换算敞口和成交数量，成交后才用当日收盘价估值。成交双向各收取 3 bps 成本及 5 bps 滑点。以开盘资产总额扣除当次费用后的可用资金确定目标金额。允许碎股，同开盘卖出所得可用于买入，现金保持非负。
- 下载使用 `auto_adjust=False`。开收盘价采用 Yahoo 的拆股统一口径。对前收已持有的资产，用其除息日每份股息及资本利得分配增加隔夜回报，模拟在该开盘及时再投资。收盘到收盘的情景和 BIL 参考收益采用相同口径。分配额只在除息日影响收益，策略信号未用 `Adj Close` 水平、未来分配或未来拆股因子。
- 换手为成交绝对金额合计除以当日开盘成交前总资产，按交易日均值年化。交易笔数按标的和开盘计算，包含建仓。CAGR 按 252 个交易日年化，Sharpe 基于日收益，超额 Sharpe 基于扣除同期 BIL 日总回报后的序列。基准从策略首次成交的同一开盘建仓并支付同档成本，之后持有。

在策略目录运行：

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 参数敏感性与前视自查

`PARAM_COMBOS_TRIED: 6`。计入官方配置、单独将窗口改为 210 或 294 个交易日、单独将最小入选权重改为 4% 或 6%，以及把交易成本和滑点同时翻倍。五个稳健性方案只跑 IS，官方配置按预定参数运行 IS、OOS 和全样本。

- 信号滞后：窗口结束索引比成交索引至少早一个交易日。开盘估值和资金约束使用前收、当日开盘及该日已生效的分配信息。收盘数据只在开盘成交后用于估值，随后可进入下次信号。
- 发布时间：模型只用日行情和除息日分配，假定 ETF 除息金额在对应开盘时已经公开。不使用宏观数据、财报或当日尚未收盘的价格。BIL 同期收益仅用于事后计算指标。
- 拆股与复权：策略使用同口径价格和分配间的比值。未来拆股对其生效日前的价格和分配施加相同尺度时，比值保持不变。单个窗口内不会使用窗口截止日之后的事件。
- IS/OOS：稳健性计算显式截断数据至 IS 结束日。官方配置固定，OOS 各次拟合只使用该信号时点可知的滚动历史，含进入 OOS 后逐日可知的数据。

用更改成交日及之后收盘价的反事实检查目标权重和开盘成交，另检查历史价格与分配同尺度缩放后信号是否一致，以及实际拆股日的收益是否出现机械跳变。

## 已知缺陷与局限

- 无独立非作者审查
- 固定资产池在事后从仍存续的 ETF 中设定，带有存续偏差及资产选择偏差。各 ETF 之间可能有重叠敞口，尤其是不同到期国债和同向风险资产。
- 样本外日期为回顾性划分，测试区间的市场事件早于本设计。单一历史样本不能代表未来经济周期或尾部损失。
- 行情与公司行动取自当前 Yahoo 快照，可能含历史修订、遗漏或数据误差。除息日及金额缺少逐时点公告档案，交易日以 SPY 的开盘观测日期为准。
- 成交以日线开盘价近似，允许碎股及同开盘卖出融资。除息日再投资简化了实际派息和交收时滞，也未模拟成交量、市场冲击、税费及利息。固定成本与滑点不能覆盖压力市场的全部执行风险。
- 未复现原文约 400 只股票、2020 年两段三个月的实验、Markowitz 等对照、随机扰动测试或 Gurobi 求解耗时比较。使用滚动等权收益门槛及公开 ETF，结果对应本实现的研究设定。
- 最差单日目标易受单个极端观测影响，对连续多日亏损没有直接限制。有限样本、相关性变化、久期集中和月内权重漂移均可能带来显著损失。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

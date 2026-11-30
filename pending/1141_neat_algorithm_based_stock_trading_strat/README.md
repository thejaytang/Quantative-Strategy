# 1141_neat_algorithm_based_stock_trading_strat

已回测 · 仅供研究 · 待审查

## 研究来源与策略思路

**NEAT Algorithm-based Stock Trading Strategy with Multiple Technical Indicators Resonance**，Li-Chun Huang，2024，CC BY 4.0。原论文于 2024 年 12 月提交 arXiv，研究样本为 1999-12-31 至 2022-11-27 的 503 只标普 500 成分股，使用 Yahoo Finance 的日度行情。作者通过 NEAT 进化循环网络，由技术指标和当前多空仓位产生买入、卖出和交易规模三项输出。训练按 90 天、150 天到一年逐步增加随机行情片段的长度，适应度综合收益、相对买入持有收益、回撤及交易行为。论文在多组随机一年窗口中评估了选定模型，也指出进化模型含有大量未参与决策的节点和连线。 [论文](https://arxiv.org/abs/2501.14736) · [全文](https://arxiv.org/html/2501.14736v1)

本实现沿用渐进训练和多目标打分，对 SPY、QQQ 使用一套共享权重的循环网络。输入为五日和十日均线乖离、慢速随机指标 K 和 D、MACD 柱线变化、CCI、Williams %R、RSI、按近期成交量归一化的 Chaikin 振荡器，以及各 ETF 当前的多头权重。指标采用固定尺度和仅依赖历史的滚动计算。两个 ETF 初始各获一半资金，各自维护现金与循环状态。买卖分数中较高者超过 0.5 时，规模分数给出相对于该 ETF 当时资金总值的请求比例。卖出用于减持当前多头。

每次拟合取截至前一交易日的 1,260 个交易日，最后 252 日留作候选选择。在其余日期中，每代抽取四个随机片段，同代候选共享片段。三阶段分别使用 63、105、252 个交易日，对应 8、5、3 代。候选的循环连接、隐藏节点数和权重均可变异，保留表现较好的个体并补入随机候选。打分包括扣费后收益、相对买入持有的收益、收盘最大回撤、上限封顶的成交奖励，以及连续持仓时长惩罚。最后一阶段的入围者用留出的 252 日选出，随机种子固定。

## 开源同类实现

- 作者的 `neat_trader`（MIT）。查阅了策略、适应度、数据抽样和进化入口。作者代码用 TA-Lib 指标，比较买卖输出，并按信号日收盘计算请求股数。这里独立实现相同的三输出结构及多目标训练，将股数计算移至执行日开盘，限制卖出量和现金，并用按时间划分的 ETF 样本训练和评估。 [仓库](https://github.com/libao3128/neat_trader)
- `NEAT-Python`（BSD-3-Clause）。查阅了项目和 XOR 教程中的候选评分、择优与结构变异流程。现有环境缺少该库，本策略以 NumPy 和 Numba 独立实现有上限的循环网络变异，省略物种划分、跨拓扑交叉和创新编号。教程本身为静态 XOR 示例。 [仓库](https://github.com/CodeReclaimers/neat-python) · [PyPI](https://pypi.org/project/neat-python/) · [教程](https://neat-python.readthedocs.io/en/latest/xor_example.html)
- `Stock-Trading-With-Neat-Algorithm`（未找到许可证）。项目用单一 MACD 和时序训练／测试切分对照朴素规则。这里使用多指标、独立的样本外冻结流程及双侧费用。 [仓库](https://github.com/Kacper-Pietkun/Stock-Trading-With-Neat-Algorithm)
- `NeuroEvolutionMarketTrader`（未找到许可证）。该例将 RSI、MACD、OHLC 与预训练 CNN 的输出联合输入；这里由同一组技术指标和循环状态学习动作，无外部模型权重。 [仓库](https://github.com/daniloaleixo/NeuroEvolutionMarketTrader)
- `stock-index-signal-backtesting`（MIT）。该例展示用历史指标对指数择时并计入成本；这里直接在有滞后的成交模拟中进化连续规模的决策。 [仓库](https://github.com/sach98/stock-index-signal-backtesting)

另检索了 `Li-Chun Huang NEAT multiple technical indicators replication`、`NEAT stock trading neat-python tutorial` 和 `NEAT technical indicators resonance QuantConnect Quantopian notebook`，未找到适用于本研究的 QuantConnect／Quantopian 同题复刻笔记本。以上来源仅用于阅读与对照，脚本未复制其代码。

## 数据、执行与复现

- 免费行情由 `yfinance` 从 Yahoo Finance 获取，使用 SPY、QQQ、BIL 的日线和公司行动。从 2009-01-02 起的行情用于指标预热及滚动拟合，末日为 2025-12-31。CSV 快照保存在 `data_cache/`，首行记录 UTC 下载时间，后续运行复用该快照。
- 报告样本内（IS）为 2016-01-04 至 2022-12-30，各年初用前一交易日及更早的历史重训。报告样本外（OOS）为 2023-01-03 至 2025-12-31，最后一组权重仅用截至 2022-12-30 的数据拟合，整个 OOS 冻结。历次换模清空循环状态，保留已有仓位及已发出的待执行信号。组合价值和成交记录跨分界连续。
- 美国市场收盘后更新盘面和信号，至少滞后一日。默认在下一交易日开盘用当时的开盘价计算数量，按单边 2 bps 佣金及 5 bps 滑点成交。买入金额含成本，最多使用该 ETF 可用现金；卖出最多使用其持仓；成交名义金额须超过该 ETF 资金总值的 0.5%。现金利息设为零，BIL 收盘到收盘总回报仅用于超额 Sharpe。
- 使用 `auto_adjust=False` 的 Yahoo Finance 拆股调整 OHLC。以期初开盘为基准向前链接总回报单位，分红和资本利得视为在除权日开盘再投资。开盘单位由此前收盘水平、当日开盘价和当日已生效的分配构成。成交后以当日收盘估值。买入持有基准在全期首日开盘等额建仓，计入相同成本，之后权重自然漂移。
- 年化按每年 252 个交易日。回撤使用每日收盘组合价值。换手率按日成交名义金额除以成交前开盘组合价值后年化。成交次数按 ETF 及日期计数，含开仓、加减仓和清仓。

在本目录运行以下命令。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视自查

- `PARAM_COMBOS_TRIED: 4`，包含默认规格以及三组只在 IS 训练和评估的变体。回撤惩罚系数由默认 0.50 分别改为 0.35、0.65，另将佣金与滑点同时加倍并据此重新训练。`RESULTS_JSON` 使用默认规格；稳健性变体的指标只输出在 `ROBUSTNESS IS` 行。
- 日线收盘和成交量只在当日收盘后进入网络。用一日及两日滞后测试了开盘成交、双侧成本和现金上限。修改成交日收盘价对当天开盘价及成交名义金额无影响。
- 检查了历史报价及成交量的统一拆股缩放对历史指标的影响，以及除权日隔夜分配与日内收益的分离。完整窗口只使用向前链接的总回报价格和因果滚动指标。
- 检查了年度重训及最终冻结的实际数据截止日，并扰动 OOS 行情、分配与成交量，确认此前的特征及最终冻结模型完全一致。

## 已知缺陷与局限

- 无独立非作者审查
- 固定的 SPY、QQQ 为事后选定的存续 ETF，成分股重合较多，存在选择偏差及幸存者偏差。论文的个股横截面和历史成分股进出不在本研究内，结果只反映该美国大盘 ETF 样本。
- IS/OOS 为回溯设定，OOS 开始日期早于论文提交日期。训练窗口重叠，验证使用一次历史窗口，种子、市场和阶段设置较少，未作多重检验校正；存在模型选择偏差、制度变化和过拟合风险。
- 循环网络是受 NEAT 启发的缩减实现，只用精英选择、结构／权重变异和随机补充。本研究省略标准 NEAT 的物种划分、基因创新编号、交叉机制和论文的完整训练规模、空头、SQN 候选筛选及随机个股测试。指标归一化和持仓时长计分也有调整。 [原论文](https://arxiv.org/abs/2501.14736) · [作者实现，MIT](https://github.com/libao3128/neat_trader) · [NEAT-Python，BSD-3-Clause](https://github.com/CodeReclaimers/neat-python)
- 执行假设允许碎股、按开盘价及固定滑点全部成交。未模拟盘口深度、部分成交、冲击成本、税收及实时数据延迟。各 ETF 资金独立，未投资现金零收益；BIL 的市价波动和基金费用使它只能作为无风险收益的代理。
- Yahoo Finance 的历史快照可能回补或修订；无法逐日重建当时可见的数据版本。统一缩放测试不涵盖供应商对部分历史日期的非均匀修订。分配按除权日开盘再投资，简化了实际的派息时间、再投资价格和税收；日终回撤会漏掉盘中极值。Yahoo Finance 限制再分发行情，快照仅在本地复用。 [数据供应条款](https://help.yahoo.com/kb/SLN2310.html)

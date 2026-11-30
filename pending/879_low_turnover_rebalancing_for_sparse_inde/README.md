# 879_ low_turnover_rebalancing_for_sparse_inde

研究回测，待 Gatekeeper 审查。

## 原文与策略

**Low-Turnover Rebalancing for Sparse Index Tracking**，Dimitrios Roxanas，2025 年首次提交。初稿题名为 *Index-Tracking Portfolio Construction and Rebalancing under Bayesian Sparse Modelling and Uncertainty Quantification*。本文采用 2026 年 7 月 8 日修订稿的题名及方法框架。论文许可为 CC BY-NC-SA 4.0。[arXiv 条目](https://arxiv.org/abs/2512.22109) · [修订稿全文](https://arxiv.org/html/2512.22109v2)

原文用 2020–2025 年 Yahoo Finance 日收益、固定的 397 只股票和标普 500 指数，按 500 个交易日拟合、按季度观察。初始建仓结合经验贝叶斯收缩、MAP、MALA 抽样、后验支持集筛选和纯多头重拟合。建仓后保留原有配置，只有已完成季度的跟踪误差恶化且调整方向有足够证据时，才在有限换手预算内做局部、自融资修复。论文考察跟踪误差、换手率与组合成分稳定性之间的取舍。[论文第 4–6 节](https://arxiv.org/html/2512.22109v2)

本实现从冻结的 30 只大型股票中建仓，跟踪 SPY 的含分配收益。采用带二次收缩的多头单纯形回归，以贝叶斯区块自助抽样估计各股票达到实际权重门槛的频率。按频率筛出最多 15 只，重拟合后一次性剔除低于 0.5% 的权重。随后在每季度首个交易日收盘后检查已结束季度的日主动收益均方根。门槛沿用论文示例，绝对触发高于 17 基点，或相对上一可评估季度上升至少 7 基点。只有有限大小的买卖配对能降低滚动拟合窗内的带换手惩罚损失，且不同区块抽样对该改进有足够一致性，才按顺序接受配对。单向预算为 1%，保留 2% 硬上限。集中度和实际权重随价格漂移。

## 开源同类实现

- Roxanas 的配套库（GPL-3.0-or-later）。阅读了构建与维护两个 notebook 的支持集、权重门槛、恶化触发、方向门槛和本地资金配对。这里保留两阶段设计，以区块自助抽样和成对增量优化替代 SAPG、FISTA 和 MALA，并使用下一交易日开盘的含成本模拟。[作者复现库](https://github.com/droxanas/Low-Turnover-Rebalancing-for-Sparse-Index-Tracking)
- `sparseIndexTracking`（GPL-3.0，另见包内 LICENSE）。阅读了 `spIndexTrack` 的跟踪损失、非负预算约束和迭代重加权。这里同样独立构建并约束多头权重，稀疏支持由区块抽样筛选，维护由误差事件与配对证据触发。[R 包与源代码](https://github.com/dppalomar/sparseIndexTracking)
- Daniel P. Palomar 的 Python 指数跟踪章节（该页面代码许可未查明）与 `skfolio`（BSD-3-Clause）。查阅了固定与漂移权重示例及滚动样本外评估接口。本实现使用实际模拟份额随价格变动，并自己处理滞后成交、成本与现金。[Python 教程](https://portfoliooptimizationbook.com/python-code/python-index-tracking.html) · [skfolio 项目](https://pypi.org/project/skfolio/)
- QuantConnect 的稀疏优化教程（该页面示例许可未查明）。仅阅读其跟踪问题与误差口径说明。本实现采用日主动收益的均方根，维护原组合中的局部配对。搜索亦覆盖 Quantopian 风格 notebook 与 PyPI。[教程](https://www.quantconnect.com/docs/v2/research-environment/applying-research/sparse-optimization)

上述参考仅用于理解方法。策略代码独立编写，价格通过 yfinance 重新下载。

## 数据与回测口径

- 价格、分配和拆股记录来自免费的 Yahoo Finance，经 yfinance 读取。原始日表按请求缓存在 `data_cache/`，带 UTC 抓取时间；同一配置重复运行优先读取该快照。跟踪误差使用 SPY 的市场收益，买入持有基准以相同的初始建仓摩擦计价。BIL 日总回报为超额 Sharpe 的短债代理，剩余现金利率为零。
- 股票池为 2024-02-26 生效的道琼斯工业平均指数 30 只成分股，名单在建仓前已公开，写入配置后冻结。历史新闻用于核对当时的静态名单。后续调入调出和全样本数据覆盖情况均不参与选股。[2019 年底成分回顾](https://finance.yahoo.com/news/dow-jones-industrial-average-changed-150013276.html) · [2020 年更替](https://finance.yahoo.com/news/stock-market-news-live-august-25-2020-223407425.html) · [2024 年更替](https://finance.yahoo.com/news/1-amazon-set-join-dow-225237962.html)
- 价格预热从 2021-12-01 起。2024-02-26 收盘发出首个信号，2024-02-27 开盘建仓。IS 截至 2026-07-08，OOS 从 2026-07-09 至 2026-11-25，OOS 延续原有仓位和现金。滚动模型可按时间顺序使用已经结束的会话；规范、参数和稳健性变体均预先固定，变体只运行至 IS 结束日。
- 手续费与滑点分别为每侧成交名义金额的 2 和 3 基点。收盘信号至少滞后一个交易日，成交日按开盘价和开盘组合价值换算模拟份额。先卖后买，按成本后的可用现金约束买入；成交日收盘价只参与随后的估值、分配再投资与新信号。标的开盘价缺失时跳过该次调整，持有标的无法估值时终止并提示。
- Yahoo 的 `Open`、`Close` 为拆股调整价格。程序以同一拆股口径的现金分配计算日收益，并给隔夜持有者在除息日收盘模拟同标的再投资。新开盘买入的份额不获当日分配。信号不使用价格水平横向排名、未来调整因子、财报或宏观数据。BIL 只用于评估；首日基准和短债代理均按开盘至收盘对齐。
- `turnover` 为成交绝对名义金额之和的一半除以开盘成交前组合价值，再在期间累加。统计包含初始建仓，另报修复换手。`n_trades` 是模拟买卖的标的笔数；跟踪误差以日主动收益均方根计，单位为基点。

## 重跑与稳健性

在当前目录运行 `/workspace/investment-system/strategies/.venv/bin/python strategy.py`。

`PARAM_COMBOS_TRIED: 5`，包含一条官方配置及四条仅在 IS 运行的预设变体。两条邻近单向预算（0.75% 和 1.25%）、手续费和滑点各翻倍，以及只建仓一次的静态持有对照。输出逐条报告 IS 跟踪误差、换手和成交笔数，官方 JSON 来自默认配置。

## 前视偏差自查

- 信号和成交。季度检查在当日收盘后，只使用已结束季度和截至当日的日收益。开盘成交函数只收当时的开盘报价；压力检查覆盖卖出上限、现金不足和修复换手上限。
- 数据可得时间与拆股。成分名单在首日信号前已公开。价格和分配进入收盘收益后才影响后续信号。BIL 只用于事后统计。已检查 Yahoo 拆股事件，并对单一标的整段历史做等比例重标，样本内路径在数值容差内一致。
- IS/OOS 分界。独立截断到 IS 截止日所得的逐日结果与长样本的 IS 段逐项一致。更改 OOS 价格同样不影响 IS；四个变体各自只读取样本内的回测切片。数据修订与回溯选择的限制见下节。

## 已知缺陷与局限

- 无独立非作者审查
- 股票池按历史公开名单冻结，但研究者回溯选择了冻结日期和股票池；结果仅适用于该静态子集。无法衡量实时成分更替、新上市、退市和更广泛的幸存者及数据可得性偏差。成分池较窄，行业与大型股风险集中，缺少多只 SPY 大权重成分。
- IS/OOS 为回溯切分，OOS 只有数月，能观察到的修复机会很少。OOS 的年化指标对短期路径敏感。
- 滑点和手续费为固定比例。开盘整笔成交、分数份额、同日卖出资金可用、零息现金均为简化；未模拟价差波动、市场冲击、结算时差、税费或开盘容量。除息日模拟再投资早于实际支付。
- Yahoo 快照会修订历史价格与公司行动，缺少逐日版本。拆股价格使用供应商口径；分拆、并购对价及数据缺失仍可能造成收益偏差，固定池不补入分拆证券。
- 与论文相比，标的池、基准收益口径、区块概率模型、恢复配对规则及成交模拟均有差异。未复现有效损失尺度的经验贝叶斯网格、MALA、恢复退出滞回、候补出资规则或论文的全面重建比较。[论文](https://arxiv.org/abs/2512.22109) · [作者复现库](https://github.com/droxanas/Low-Turnover-Rebalancing-for-Sparse-Index-Tracking)
- 区块抽样假设近邻块以外的依赖较弱，持续性市场冲击会使方向概率过于乐观。拟合损失用固定当前权重近似未来跟踪，局部贪心配对可能遗漏需同时调整多只的改进。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

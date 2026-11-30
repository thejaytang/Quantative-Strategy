# 848_model_free_portfolio_allocation_in_conti

研究状态为已回测，待 Gatekeeper 审查。

## 思路与论文

原文为 Henry Chiu（2024）的 *Model-free portfolio allocation in continuous-time*，许可为 CC BY 4.0。本策略依据初稿第 5.2 节的定理 5.18 和例 5.19，另参照修订版的定理 5.20 和例 5.21。[论文主页](https://arxiv.org/abs/2411.05470) · [2024 年初稿](https://arxiv.org/html/2411.05470v1) · [2026 年修订版](https://arxiv.org/html/2411.05470v4)

论文第 4 节以因果泛函的偏微分方程表述连续时间自融资，并把财富写成沿价格路径计算的乘积极限。第 5.1 节按历史财富聚合有限个专家，第 5.2 节把这个构造推广到路径依赖专家及零收益现金形成的凸包，并在有限二次变差、跳幅受限及相关正则性条件下讨论相对最优凸组合的渐近误差。论文给出数学例子，未设定实证市场、样本期、交易频率、摩擦或调参方案，数据可用性声明为不适用。[论文全文](https://arxiv.org/html/2411.05470v1)

这里保留例 5.19 的三个配置成分。第一个专家每日开盘等权再平衡。第二个专家在预热起点以等额建立买入持有路径，随后权重按各 ETF 的总回报自然漂移。第三个成分是零利息现金。每个候选混合向量对三个成分施加固定比例，组合的 ETF 权重随买入持有专家的路径变化。用二维 Gauss–Legendre 求积在三成分的均匀单纯形上近似积分，默认每轴 12 个节点，并纳入向三角形作变量变换的雅可比权重。各节点是同一模型的数值积分点。

虚拟候选在单个区间的毛增长倍数为一加上各成分按期初权重加权的收益率。每个信号使用最近 120 个已结束的开盘至开盘区间，以及信号日开盘至收盘的部分区间。各候选的累计增长乘以其求积先验，归一化后对候选混合比例加权，再用信号日收盘时的买入持有权重映射到 ETF。实证采用日频离散乘积、有限窗口、每五个交易日执行一次以及单边摩擦。论文的连续时间方程和误差界留在理论设定中。基准将三个成分的混合比例固定为均匀先验均值，各占三分之一，共用资产、时点和摩擦口径，用于衡量动态学习比例的增量。

## 开源同类实现

- `Marigold/universal-portfolios` 的 `UP`，Feedback MIT License（FMIT）。阅读了其用已实现价格比更新恒定再平衡组合财富、随后归一化加权的顺序。本策略独立实现相同的先观察后更新逻辑，将候选空间设为路径依赖专家与现金的凸包，改用确定性求积。[源码](https://github.com/Marigold/universal-portfolios/blob/master/universal/algos/up.py) · [PyPI](https://pypi.org/project/universal-portfolios/) · [许可](https://raw.githubusercontent.com/Marigold/universal-portfolios/master/LICENSE)
- `OLPS` MATLAB/Octave 工具箱，Apache-2.0。阅读了上一期数据生成本期权重的循环，以及在权重空间随机游走的实现。本策略采用同样明确的时序，独立编写收盘信号、开盘资金约束和确定性积分。[工具箱与许可](https://github.com/OLPS/OLPS) · [循环](https://raw.githubusercontent.com/OLPS/OLPS/master/Strategy/up_run.m) · [随机游走](https://raw.githubusercontent.com/OLPS/OLPS/master/Strategy/up_expert.m)
- `Quant-trading` 的 ETF 在线组合比较笔记，Feedback MIT License（FMIT）。参考了在同一 ETF 池对照在线策略与普通规则的实验设计，本实验用同一组三成分的固定混合作对照。[笔记](https://github.com/gsamarakoon/Quant-trading/blob/master/OLPS_Comparison.ipynb) · [许可](https://raw.githubusercontent.com/gsamarakoon/Quant-trading/master/LICENSE)
- Andrew Charles Jones 的 Cover 教程笔记（仓库未见许可证）和 Universal Portfolio Framework（索引中的项目说明标注 MIT，检索时无法打开源码许可文件）均为一阶 Cover 方法的线索，仅用于定位同类研究。[教程](https://github.com/andrewcharlesjones/universal_portfolios) · [框架](https://github.com/AdrianRasoOnGit/universal-portfolio-framework)

Chiu 论文专用的官方代码或复现包检索结果为 `none found`。检索覆盖论文页面、GitHub、复现包索引、PyPI、教程及 QuantConnect、Quantopian 风格笔记。检索词包括 `"2411.05470" "code" Henry Chiu GitHub replication`、`"Model-free portfolio allocation in continuous-time" code replication GitHub Zenodo OR OSF OR PyPI`、`Cover universal portfolio Python GitHub universal-portfolios PyPI` 和 `"universal portfolio" Cover online portfolio QuantConnect Quantopian`。代码均为独立实现，正式回测重新从 Yahoo Finance 取数。

## 数据、样本和成交

- 仅用 yfinance 下载的 Yahoo Finance 免费日线，默认资产池为 SPY（美股）、TLT（长期美债）、GLD（黄金）。BIL（短期限美国国库券 ETF）只用于计算超额夏普。`data_cache/` 保留 yfinance 原始返回表的完整 CSV 序列化及 UTC 抓取时间，CSV 首行为 `# fetched_at=<ISO time>`。日期边界应为实际交易日。代码在报价缺失或覆盖范围不足时报错。
- 预热起点为 2008-01-02 开盘。样本内为 2009-01-02 至 2018-12-31，样本外为 2019-01-02 至 2025-12-31，均含首尾。样本外延续已有组合、调仓日历和历史信息，按时间顺序更新。
- `auto_adjust=False`。使用 Yahoo 已按拆分归一的 `Open`、`Close`。`Dividends` 及下载表包含的 `Capital Gains` 按除息日开盘再投入相同 ETF，向前构造总回报单位。含分配的隔夜增长归前一收盘已持有的份额。当日开盘新增份额以除息后的单位价格建立。Yahoo `Adj Close` 保留在原始缓存中，模型使用前向构造的价格。
- 首个样本日开盘开始成交，此后每五个交易日成交一次。目标来自成交日前一个交易日的收盘；成交以当日开盘总回报单位价格和成交前价值计算，随后按当日收盘估值。采用零碎份额及单边 5 bps 交易成本和 3 bps 滑点，均乘以买卖名义额。求成交后财富时先预留总摩擦，使全部买入可由既有现金和卖出收入覆盖。
- 换手由每次买卖名义额之和除以成交前开盘价值，再按 252 个交易日年化。单个 ETF 的名义额变化超过开盘价值的 `1e-10` 时计一笔。超额夏普为净日收益减 BIL 总回报后计算的年化夏普，首日的 BIL 收益也从开盘起算。各段最大回撤以该段期初价值为起点。

## 样本内稳健性与前视自查

`PARAM_COMBOS_TRIED: 5`，包括默认 120 日、90 日、150 日、从预热起点累积的扩展窗口，以及默认窗口下成本和滑点各翻倍。四项变体只接收截至样本内最后一日的输入，数字由 `ROBUSTNESS (IS only)` 输出。默认值依据 C487 和论文例子的事前映射设定，`RESULTS_JSON` 始终使用默认配置，基准和求积节点计作对照与数值积分。

- **信号滞后。** 收盘信号只包含已完整结束的开盘区间及当日已结束的日内区间。模拟在当日开盘取用至少一个交易日前的目标，再算收盘价值。
- **数据可用时间。** 输入仅为 ETF 日线、分配和拆分事件。开盘成交使用已经观察到的开盘价，收盘字段在该日收盘后用于更新。以除息日开盘前已公告的分配金额为建模假设，现金利率或宏观发布数据不参与信号。
- **拆分与复权。** 拆分由 Yahoo 报价的统一单位处理，分配只从除息日向前累积。开盘单位价格与成交日的收盘价、`Adj Close` 及后续分配无关。实测扰动成交日收盘价，检查此前信号及当日开盘成交量。
- **样本隔离。** 实测将输入截断至样本内截止日，信号及逐日回测与全期运行的同期结果一致。稳健性调用使用这个前缀，样本外沿用同一正式配置连续执行。

## 复现

在本目录执行，脚本最后一行给出 `RESULTS_JSON`。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 已知缺陷与局限

- 无独立非作者审查
- 固定 ETF 样本池是在事后选取的，带有幸存者与资产选择偏差。样本内外是回顾性切分，样本外仍属历史回放。买入持有专家也受所选预热起点影响。
- 虚拟候选按日频毛收益学习，实际组合每五个交易日扣费执行，摩擦与持有路径会使两者分离。有限窗口、离散时间和有限求积会改变跟踪性质。未复现连续时间自融资方程、有限专家算法的单独实验、分组构造或渐近误差验证。[论文全文](https://arxiv.org/html/2411.05470v1)
- 开盘价与按该价确定的份额被假设可同时用于模拟成交。模型允许零碎份额，使用固定比例摩擦及零息现金，省略报价深度、成交容量、实物交收、税费和实际现金利息。BIL 仅为超额收益代理，存在基金摩擦和市价波动。
- 除息时再投入是假设，实际支付日和公告时间没有逐笔快照，实际现金可用时间与模拟可能不同。Yahoo 数据可能回修，公司行动和拆分字段缺乏独立核对；所有标的一起缺失的交易日也可能逃过有价检查。
- 股票、长久期债券和黄金可能同时下跌，相关性可能随市场环境变化。历史财富加权会向近期获利的混合配置偏移，现金配置则可能拖累上涨期收益。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

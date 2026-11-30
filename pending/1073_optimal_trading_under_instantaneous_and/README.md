# 1073_optimal_trading_under_instantaneous_and

研究状态为已回测，待审。

## 原论文与策略思路

Patrick Chan, Ronnie Sircar, Iosif Zimbidis（2025），*Optimal Trading under Instantaneous and Persistent Price Impact, Predictable Returns and Multiscale Stochastic Volatility*。arXiv 版本采用非独占分发许可。作者另发布了 2025 年 12 月的修订稿，未注明单独的复用许可。[原论文](https://arxiv.org/abs/2507.17162) · [作者修订稿](https://sircar.princeton.edu/sites/g/files/toruqf5981/files/documents/optimal_trading_revised.pdf)

论文用均值回归因子描述预期收益，令瞬时交易成本随交易速率平方增长，并用受有符号交易推动、随时间指数衰减的状态描述持续冲击。作者求解无限期 Hamilton–Jacobi–Bellman 方程。快波动因子的一阶修正为零，需计算更高阶项。慢波动因子通过常波动解及收益与波动的相关性修正目标。数值部分用小冲击展开减少逐路径逐时点的求解开销。第 6 节分别用 Heston 快因子和 CIR 慢因子做两年蒙特卡洛比较，参数为模拟设定，未提供市场历史样本。第 7 节将渐近误差的严格证明、时变流动性和非线性冲击留作后续研究。[论文全文](https://arxiv.org/html/2507.17162v1)

本策略用 SPY 的 63 日和 252 日总回报动量代理预期收益，两个窗口均跳过最近 21 个交易日。用慢尺度波动标准化动量，再经双曲正切限制极值。两个日收益预测分别按 21 日和 63 日半衰期衰减。风险预测用 5 日与 63 日的日对数收益方差，最低波动率为年化 5%。快方差与慢方差的差距在预测期内以 5 个交易日为半衰期衰减。

每天以开盘权重为起点，规划 15 个交易日的有符号权重变化。目标函数在预测收益、逐期方差风险、二次瞬时冲击和会随交易累积并衰减的价格冲击之间取舍。用二次型消去后续交易，求出含比例费用的第一步，再按现有份额和可用现金截断。第二天用新信息重算。该日频滚动规划保留论文的可预测收益、快慢波动和冲击状态，使用有限期限二次模型及观测波动率替代论文的连续时间扩散、渐近修正和模拟检验。风险厌恶系数为 5，其余配置值是本研究的固定设定。

## 开源同类实现

C515 原论文的官方代码及逐项复现包为 `none found`。检索覆盖 arXiv、作者页面、GitHub、PyPI、教程以及 QuantConnect / Quantopian 风格笔记本，检索词包括 `2507.17162 Chan Sircar Zimbidis github code replication`、`Patrick Chan Iosif Zimbidis optimal trading replication PyPI MATLAB`、`Gârleanu Pedersen dynamic trading predictable returns GitHub Python aim portfolio`、`multi-period portfolio optimization cvxportfolio PyPI` 和 `2507.17162 Chan Sircar Zimbidis supplementary code notebook QuantConnect Quantopian`。以下参考均用于研读方法，代码为独立实现。

- **Cvxportfolio（GPL-3.0-or-later，PyPI 标为 GPLv3）**。阅读 Case-Shiller 多期例程中的风险、费用和约束设置，参考滚动规划只执行第一步的做法。例程用月频房地产数据和线性费用，本策略用日频 SPY、自身交易产生的指数衰减冲击和快慢方差预测。[GitHub](https://github.com/cvxgrp/cvxportfolio) · [例程](https://github.com/cvxgrp/cvxportfolio/blob/master/examples/case_shiller.py) · [PyPI](https://pypi.org/project/cvxportfolio/)
- **dynamic-trading-RL/dynamic-trading（未找到明确许可）**。阅读 `AgentGP` 的交易规则和信号衰减权重，参考二次摩擦下渐进移动的机制。该规则使用 Gârleanu–Pedersen 的解析步长，本策略在每次开盘用风险预测和冲击状态共同求出第一笔交易，未引入其数据或强化学习框架。[GitHub](https://github.com/dynamic-trading-RL/dynamic-trading) · [策略源码](https://github.com/dynamic-trading-RL/dynamic-trading/blob/main/dynamic_trading/benchmark_agents/agents.py)
- **Mrinal-g/dynamic-trading-predictable-returns（MIT）**。研读项目说明中的部分调仓、因素持续性和比较基准。项目说明采用 VAR、因素组合与强化学习，本策略采用固定衰减率、单只 SPY 和显式冲击状态。[GitHub](https://github.com/Mrinal-g/dynamic-trading-predictable-returns)

## 数据、样本与成交

- 使用 yfinance 的历史行情解析器和 `query2.finance.yahoo.com` 免费公开日线。SPY 是唯一风险资产，也是买入持有基准。BIL 的含分派日收益只用于计算实现的超额夏普。现金利率设为零。历史请求从 2006-07-01 开始供指标预热。样本内为 2008-01-02 至 2016-12-30，样本外为 2017-01-03 至 2025-12-31，持仓、现金及冲击状态在切分日连续保留。[Yahoo Finance](https://finance.yahoo.com/) · [yfinance（Apache-2.0）](https://github.com/ranaroussi/yfinance)
- 日线用 `auto_adjust=False`。开盘和收盘均为 Yahoo 的拆分归一价，不用 `Adj Close`。以当日分派加收盘价相对上一日收盘价计算总回报。分派只归属于除息日开盘前持有的份额，在该日收盘按收盘价模拟再投资，不增加当日开盘的可用现金。基准采用同一计价口径。
- 收盘后的信号默认滞后一交易日。下一交易日以开盘价和当时可用现金确定成交数量，随后才用收盘价估值。模拟持有多头和现金，允许分数份额。买入上限计入全部费用，卖出上限为已有份额。基准在首个样本开盘买入并持有，首笔采用相同费用模型。
- 每笔按成交金额扣除佣金 1 基点和滑点 2 基点。设成交名义额占开盘前资金的有符号比例为 `d`，该笔额外扣除开盘前资金乘以 `0.5 × (50 + 8) / 10000 × d² + h × d`，其中 `h` 为开盘前已有冲击。每笔成交使 `h` 增加 `8 / 10000 × d`，随后以三个交易日为半衰期衰减。冲击模型只用于决策与成交费用，历史报价仍视为外生。换手率为每天绝对成交比例均值乘以 252。交易笔数按非零开盘成交计数，不包含分派再投资。
- Yahoo 接口返回 JSON。脚本完整保存 yfinance 返回的原始表为 `./data_cache/` 下的 CSV，首行为下载时间。首次下载和缓存重跑采用相同解析路径，`DATA_FETCHED_AT` 报告两份快照中较晚的时间。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视自查

- `PARAM_COMBOS_TRIED: 6` 包含默认策略、买入持有基准和四个仅样本内运行的替代设定。快窗口分别从默认 5 日改成 4 日和 6 日，另检查佣金及滑点同时翻倍，以及只使用慢方差。最终输出始终使用默认配置。
- **信号与数量**。窗口只向后取数，特征在收盘后计算再按交易日滞后。开盘数量由滞后特征、此前状态、开盘价及现金决定。收盘价和当日分派只在成交完成后用于估值和再投资。
- **数据可用时间**。只用交易结束后的日线与除息日分派记录，无财报、宏观发布时间或成分变更信号。BIL 的当日收益只进入事后统计。收盘信号通过下一交易日开盘执行给日线发布时间留出间隔。
- **拆分与调整**。信号及回报使用同口径价格比率，再投资和交易使用相同的拆分归一份额单位。后续拆分对先前价格和份额单位的同比例重标抵消。未使用会随未来分派重标的 `Adj Close`。
- **样本分离**。稳健性分支只接收截至样本内结束日的数据。默认参数在运行前确定。样本外滚动指标只纳入当时已经结束的交易日，既无全样本拟合也无样本外参数选择。
- 用缓存实测后验数据扰动和样本截断。改变成交日及以后收盘价和分派，该日及此前的开盘成交和现金一致。将价格与分派同比例重标，收益和成交金额比例一致。另核对 BIL 拆分日无价格断层、完整路径与截断路径在样本内一致，以及全期模拟现金始终非负。

## 已知缺陷与局限

- 无独立非作者审查
- SPY 和 BIL 为回顾性选择的长期存续 ETF，存在产品选择及幸存者偏差。单一美国股票指数无法代表其他市场，不涉及历史成分股逐日重建。
- 样本切分为回顾性设置。样本外仍是同一历史市场，缺少前瞻或独立检验。快慢窗口和固定衰减的动量预测遇到结构突变时可能失效。
- 日频方差代理不等同于论文的潜在快慢扩散过程。未复现 HJB 方程、渐近修正、收益与慢波动的扩散相关项或两年蒙特卡洛试验。规划期限有限，后续规划交易放松多头、现金和比例费用约束，仅第一步实际受约束，可能低估未来调整代价。[原论文](https://arxiv.org/abs/2507.17162)
- 费用与冲击系数为假设值，未从订单簿、逐笔成交或资金规模校准。历史报价不受策略影响，冲击只作用于模拟成交，可能低估开盘、流动性紧张或大额交易时的成本。成本模型允许一笔反向交易获得先前冲击留下的价格改善。
- 开盘价代表日线的开盘记录。按开盘价获取任意分数份额、除息日收盘即再投资、零现金利率和忽略税费及现金交收周期均为简化。现金分派的真实支付可能晚于模拟再投资，BIL 也受到自身费用和报价波动影响。
- Yahoo 历史数据、拆分和分派可能修订。缓存只保存下载时的快照，无法核对逐日历史版本、实际公告时刻或分派的支付时间。

# 771 有限期限交易边界的比较静态

研究项目 JOB-20261125-quant-strategy-burn，候选 C310。已回测，待 Gatekeeper 审查。

## 原论文

**Comparative Statics of Trading Boundary in Finite Horizon Portfolio Selection with Proportional Transaction Costs**  
Jintao Li, Shuaijie Qian，2024。  
https://arxiv.org/abs/2412.13669

初稿第 2 节把单只风险资产建模为常系数几何布朗运动，以固定利率配置无风险资产。交易按买卖金额分别扣除比例成本，终端效用以扣除清算成本后的财富计算。论文利用效用的齐次性，把连续时间控制问题化为现金与股票价值比率的一维双障碍问题。第 3 节证明成本调整后的买卖边界具有单调性，并说明允许融资时原始边界未必单调。第 4 节讨论无消费模型中风险溢价、风险厌恶和波动率的比较静态。初稿图 1 使用两年期限及设定的漂移、利率、波动和费率，没有市场数据、历史样本或业绩切分。风险溢价为正是原文模型的假设。一般幂效用加入消费后，论文的比较原理仍待推广。 [2024 年初稿](https://arxiv.org/abs/2412.13669v1) · [2026 年期刊版](https://link.springer.com/article/10.1007/s11579-026-00415-8)

## 开源同类实现

原论文的官方代码及直接复现包 `none found`。检索覆盖 arXiv、期刊、作者主页、GitHub、PyPI、QuantConnect 和 Quantopian 风格笔记本。使用的检索词包括 `"Comparative Statics of Trading Boundary" "Li" "Qian" arXiv Github implementation code 2412.13669`、`"2412.13669" code replication GitHub PyPI QuantConnect Quantopian`、`site:github.com "no-trade region" proportional transaction costs portfolio numerical rebalancing code Python CRRA` 和 `site:quantconnect.com OR site:quantopian.com OR site:pypi.org portfolio no trade region rebalancing threshold transaction cost notebook`。

- **ballast-bist**（Apache-2.0）。阅读了 `rebalance_band_test.py`。该脚本按市值漂移后的权益权重监测固定阈值，越界后回到固定目标，并用价差代理扣费。这里同样逐日检查漂移后的权重，采用有限期效用求得的时变边界、越界时调至最近边界，并以滞后信号及开盘价执行。 [脚本](https://github.com/caganco/ballast-bist/blob/main/scripts/rebalance_band_test.py) · [许可证](https://github.com/caganco/ballast-bist/blob/main/LICENSE)
- **portfolio-forecast 0.2.0**（MIT）。阅读了 `simulate_rebalancing_MVO`，该实现用漂移后权重和外部目标比较换手阈值，按指定日期的收盘价全量调仓，未计交易成本。这里借鉴权重漂移和区间内继续持有的机制，用期末清算效用推导边界，并以开盘可用资金和双向成本计算成交。 [PyPI](https://pypi.org/project/portfolio-forecast/0.2.0/) · [源码](https://github.com/YohoCodes/portfolio-forecast/blob/v0.2.0/src/portfolio_forecast/performance/simulate.py) · [许可证](https://github.com/YohoCodes/portfolio-forecast/blob/v0.2.0/LICENSE)
- **Cai、Judd、Xu 的数值动态规划**。参考论文第 3 节用逆向递推和 Gauss–Hermite 求积处理对数正态收益的方式。本实现用一维权重网格、线性插值及比例成本下的买卖价值包络，简化其多资产数值优化。未定位到配套代码发布。 [方法论文](https://arxiv.org/abs/2003.01809)

代码独立编写，以上资料用于比较建模和执行方法。

## 策略与论文的差异

组合只持有 SPY 与合成现金。月末用最近 252 个交易日的 SPY 总收益估计年化对数漂移与方差，并采用当时可用的三个月国债收益率。布朗模型的无摩擦参考为 Merton 股票权重，即年化算术漂移减现金对数利率再除以方差，并限制在 0 到 1。允许估计的风险溢价为负。实际权重根据两端交易边界调整，边界由效用和成本决定。

默认采用两年（504 个交易日）的有限期限模型，在每次月度更新时重新起算。模型用对数终端效用、固定利率及对数正态风险资产收益，按日用 Gauss–Hermite 求积和一维网格逆向计算。终点的模型价值扣除假设清算成本。每个剩余期限和开盘权重对应买入、持有或卖出，越界时只移至最近边界。保留原文的比例成本、有限期限、终端清算和无交易区间，采用无消费模型、禁止融资和卖空的约束，以及离散交易时点。模型中的终点清算用于推导边界，历史模拟按月向前滚动，回测截止按收盘市值计量。

## 数据与成交

- **数据与切分**。SPY 和 BIL 的免费 Yahoo Finance 日线及分派事件由 yfinance 获取。现金代理为 FRED 的 DGS3MO，年报价按有效年利率近似转换，现金按 ACT/365 计息。用上一个交易日可得利率计算隔夜和日内现金收益，日内按常规交易时长 6.5 小时近似。预热自 2007-06-01 起，回测自 2009-01-02 至 2025-12-31。样本内截至 2018-12-31，样本外自 2019-01-02 开始并承接持仓和现金。源数据及抓取时间存于 `data_cache/`。 [FRED CSV](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS3MO)
- **执行**。月末收盘数据计算的边界最早从下一交易日开盘起生效，其后按同一组模型参数和逐日变化的剩余期限执行。每次开盘将已有 SPY 份额按当时开盘价估值，以事先确定的上下界计算有符号成交数量，区间内成交量为零。只允许用扣除费用后可用的现金买入，允许零碎份额。成交日收盘价用于日终估值和未来信号。双向每次成交收佣金 5 基点和滑点 3 基点，均按开盘成交额计算。
- **价格口径**。`auto_adjust=False` 获取 Yahoo 的拆分归一化开盘价、收盘价及分派事件。除息日开盘按总收益约定将分派再投资到隔夜已持有的份额。SPY 在数据窗内没有拆分。BIL 的比例收益使用同一拆分口径的开盘价、收盘价及分派，2017-11-30 的反向拆分无需再乘拆分系数。成交数量使用 SPY 开盘价，日线中的 `Adj Close` 不参与信号或成交。 [Yahoo 调整规则](https://help.yahoo.com/kb/SLN28256.html) · [BIL 拆分公告](https://www.sec.gov/Archives/edgar/data/1064642/000119312517353499/d481888d497.htm)
- **基准与统计**。基准于首个回测日用同一开盘时点和费率买入 SPY 并持有。超额夏普使用逐日减去 BIL 总收益后的序列，其他夏普采用未扣现金收益的策略日收益。年化按 252 个交易日，换手为实际买卖金额占成交前开盘组合价值之比的年化和，交易次数按非零成交计。

## 稳健性与前视自查

实际运行的参数组合共 5 组（`PARAM_COMBOS_TRIED: 5`），包括默认设定及四组只在样本内执行的变体。敏感性分别使用 210 和 294 日估计窗，另测试双倍佣金和滑点，以及将权重网格由 401 点提高至 801 点。所有正式结果使用 `config.yaml` 的默认参数。

- **信号滞后**。滚动统计截至信号月末收盘。程序检查边界启用行与信号行的间隔，开盘价只用于已有份额估值和执行预定边界。修改一次成交日收盘价并重算收益后，当天开盘成交及此前路径逐项一致。
- **发布时间**。美联储 H.15 日报通常在美东 16:15 发布。每个交易日采用观测日期至少早两个自然日的 FRED 利率，并向过去查找缺失值。缓存保存当前历史下载，无法逐日核对历史更正。 [H.15 发布时间](https://www.federalreserve.gov/releases/h15/)
- **拆分与复权**。SPY 拆分检查覆盖预热和回测数据。BIL 在反向拆分日使用同一拆分基准计算收益。两只 ETF 只在对应除息日使用分派。
- **样本切分**。稳健性输入截断于样本内截止日。程序逐行检查独立的默认样本内回测与全期运行的样本内前缀完全一致，样本外滚动窗口只吸收当时已经发生的历史。

## 局限与复跑

SPY 和 BIL 是事后选定且持续存续的 ETF，结果受资产选择和存续偏差影响。样本外是预先指定的历史留出期。Yahoo 和 FRED 的历史数据仍可能被供应方回补或更正。漂移估计对样本窗口敏感，几何布朗运动难以描述跳跃、波动聚集及危机相关性。模型只观察单一权益市场，在配置上可能长期处于全现金或全 SPY 的边界。开盘按已知价格即时成交、分派在除息日即时再投资及固定比例滑点均属近似。研究未纳入真实开盘撮合、税费、结算及市场容量，也未把国债收益率视为真实现金产品的成交收益。

在本策略目录执行以下命令。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

标准输出包括数据抓取时间、复权口径、样本内稳健性及默认策略和基准指标。末行为 `RESULTS_JSON`。本次运行见 [logs/official.log](logs/official.log)。


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

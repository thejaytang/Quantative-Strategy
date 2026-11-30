# 835 跨资产对数障碍配置

研究项目 JOB-20261125-quant-strategy-burn，候选 C444。状态为已回测，待审。

## 论文与策略思路

Jeonggyu Huh, Jaegi Jeon, Hyeng Keun Koo, Byung Hwa Lim（2025），**Breaking the Dimensional Barrier for Constrained Dynamic Portfolio Choice**。采用 2025 年 11 月 6 日修订的 v6。论文采用 arXiv 非独占分发许可。[候选论文](https://arxiv.org/abs/2501.12600) · [v6 全文](https://arxiv.org/html/2501.12600v6) · [论文许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)

原论文在连续时间 Merton 模型中联合优化消费与投资。PG-DPO 先在模拟路径上训练神经网络控制策略。P-PGDPO 用反向传播估计伴随量，再以对数障碍和牛顿法求解逐状态的哈密顿量最大化问题。论文对卖空限制和消费上限做实验。无卖空实验用常参数模拟市场、固定无风险利率和 CRRA 风险厌恶系数 2，投资期限为 1.5 年，步长 0.075，测试 2、10、100 个风险资产，并以解析 KKT 解作为参照。实验样本来自模拟路径，没有历史市场样本期。[论文第 4 至 6 节](https://arxiv.org/html/2501.12600v6)

本策略沿用 CRRA 风险厌恶系数 2、非负权重与预算约束、以及在可行域内部求解的对数障碍。每月用过去 252 个交易日的联合收益构造重叠的 21 日情景，对较近情景按 126 个交易日半衰期加权。每个情景下，各资产的 21 日总收益因子先除以同期 BIL 的收益因子。将这些相对收益因子按配置权重加总后，最大化其加权 CRRA 效用及各约束松弛量的对数之和。效用项乘以 252/21，使默认障碍强度 0.002 对应这一目标函数尺度。求解用带回溯线搜索的阻尼牛顿法。

风险 ETF 单只权重上限为 30%。股票与房地产、债券、黄金与商品三组上限分别为 60%、65%、40%。约束作用于再平衡目标，余额分配给 BIL。窗口长度和月度频率采用 C444 的落地设定。情景长度、半衰期、障碍强度、权重上限和交易费用是本次研究的预设参数。

## 开源同类实现

- 作者的 PG-DPO 伴随论文实现对应 arXiv:2504.11116，仓库未见明确代码许可。阅读了主循环中的模拟路径和策略网络训练，以及 Riccati 方程参照解。它说明了模拟与求解的分工。本策略用历史 ETF 联合情景计算单期效用，由独立编写的数值求解器产生目标权重。[PG-DPO 仓库](https://github.com/huhjeonggyu/PGDPO) · [训练主循环](https://github.com/huhjeonggyu/PGDPO/blob/main/main.py) · [解析求解模块](https://github.com/huhjeonggyu/PGDPO/blob/main/analytical_solver.py)
- PyPortfolioOpt 使用 MIT 许可。阅读了二次效用优化接口与协方差收缩实现，用于理解如何显式处理权重约束，以及常见均值与协方差估计的局限。本策略对同步多资产情景直接求期望效用，用对数障碍处理单只和组别集中度，并单独模拟滞后成交与费用。实现均为独立编写。[PyPortfolioOpt 仓库](https://github.com/PyPortfolio/PyPortfolioOpt) · [二次效用优化](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/efficient_frontier/efficient_frontier.py) · [风险模型](https://github.com/PyPortfolio/PyPortfolioOpt/blob/main/pypfopt/risk_models.py) · [PyPI](https://pypi.org/project/pyportfolioopt/)
- QuantConnect 的一年窗口均值方差示例用于只读核对常见的配置结构与集中风险，页面未见明确代码许可。该页面仅用于文献比较。[Classical Asset Allocation with Mean-Variance Optimization](https://www.quantconnect.com/forum/discussion/3216)

用论文全名及 `2501.12600 P-PGDPO GitHub replication` 搜索了论文配套实现，未找到与 v6 对应且许可明确的代码。还搜索了 `PyPortfolioOpt portfolio optimization shrinkage PyPI` 和 `QuantConnect mean variance portfolio optimization monthly notebook` 等同类教程。

## 数据与回测

- 行情来自 Yahoo Finance，经 yfinance 获取美国上市的美元 ETF 日线和公司行为。风险资产为 SPY、EFA、EEM、VNQ、IEF、TLT、TIP、LQD、GLD、DBC。BIL 是防御资产，也是超额夏普的代理。基准为每月按同一执行和成本规则再平衡的 60% SPY、40% IEF。[Yahoo Finance](https://finance.yahoo.com/)
- 下载区间从 2008 年 9 月起，初期数据用于预热。回测从 2010 年 1 月 4 日至 2025 年 12 月 31 日，样本内至 2020 年 12 月 31 日，样本外从 2021 年 1 月 4 日开始。组合状态连续跨过切分点。样本外继续按固定参数用截至当时的滚动数据估计情景。
- 月末交易日收盘后生成权重。默认滞后一个交易日，按下一交易日开盘价估值、确定交易规模并模拟成交。手续费和滑点各为单边 5 基点，均按实际成交额扣除。开盘调整用扣费后的可用资金求解买卖金额，现金不得为负。
- 价格用 `auto_adjust=False` 的 Yahoo 拆股口径开盘价和收盘价，信号使用相邻收盘价及截至当天的除息分配。模拟将除息日分配计入前收盘持有头寸的应收款，经过 30 个交易日才成为可用现金。成交金额及损益按拆股同口径价格比率计算。现金余额按零息处理。
- 换手率为每日买卖成交额合计除以开盘成交前组合价值，再按 252 个交易日年化。交易笔数按资产计。超额夏普率用日收益率减去 BIL 当日含分配收益后的序列计算。
- `data_cache/` 保存 yfinance 返回的完整表格的原始 CSV 序列化，首行标记 UTC 抓取时间。运行优先读取同一快照。

在策略目录内运行。

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视自查

`PARAM_COMBOS_TRIED: 5`。包含默认设定、三个仅样本内的障碍强度变体（0.001、0.0015、0.003），以及一个仅样本内的费用压力测试（手续费和滑点各 10 基点）。正式结果使用默认设定，基准单独计算。

- 信号与成交时点。估计窗口止于月末收盘，成交日的开盘价格用于计算规模，收盘价格用于成交后的估值。
- 数据可得性。仅使用市场日线和除息事件。模型在收盘后才使用同日数据，收益分配经延迟后方可投入。无宏观或财报数据。
- 拆股与复权。信号基于同口径相邻收盘及除息分配；成交使用拆股口径开盘价。代码无需从成交日收盘推算开盘复权因子。
- 样本内外隔离。敏感性和压力测试用截断至样本内的数据计算。程序断言，加上样本外记录后，样本内的默认权重仍逐期完全一致。

回放检查扰动了首个成交日收盘价，得到完全相同的目标权重和开盘交易金额。另对快照中的 BIL 反向拆股、分配资金的延迟入账以及默认设定各次调仓的资金约束做了检查。

## 已知缺陷与局限

- 无独立非作者审查
- ETF 池是事后固定并包含存续至今的产品，存在产品选择与存续偏差。样本内外切分也是历史回放中的设定，样本外不代表前瞻观测。
- Yahoo Finance 提供当前历史快照，价格和分配可能被补录或修订。除息日金额依据历史公司行为记录，缺少可逐笔核对的首次发布时刻及实际支付日。固定 30 个交易日的现金延迟是代理，真实派息时点可能更早或更晚。
- 开盘撮合同步完成，允许碎股和用同一次调仓的卖出款为买入提供资金。固定费率忽略价差变化、冲击、成交量、部分成交、税和资金交收细节。BIL 有价格波动与基金费用，闲置现金则按零息处理。
- 权重上限只约束再平衡时的可用资产配置。持有期间的价格漂移以及应收分配会改变整体权重。BIL 权重没有单只风险资产上限。
- 历史情景重叠，独立情景数远少于名义数量。效用最优权重对收益窗口、市场结构变化和压力时期的资产联动敏感。障碍本身会偏向内点，可能分配给预期效用较低的资产。
- 这是基于实盘行情的单期效用代理。论文的动态消费、神经网络、伴随过程、连续时间哈密顿量和维度扩展实验均未复现。有限 ETF 池的回测无法检验论文的 KKT 误差界或规模结论。[论文 v6](https://arxiv.org/html/2501.12600v6)


## 审查说明

进入仓库前的审查为作者（Codex）自审，不是独立第三方审查。审查记录见 REVIEW_codex_self.md。

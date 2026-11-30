# 1070_heterogenous_macro_finance_model_a_mean

研究用途，已回测，待独立审查。策略在美国股票 ETF SPY 与短期国库券 ETF BIL 之间分配权重。它用地区银行股、投资级信用债和大盘波动估计金融压力，检验压力累积后下调股票敞口、压力缓解后逐步恢复敞口的规则。

## 论文与策略思路

- **Heterogenous Macro-Finance Model: A Mean-field Game Approach**，Hoang Vu, Tomoyuki Ichiba，2025。arXiv 非独占分发许可。 [论文](https://arxiv.org/abs/2502.10666) · [全文](https://arxiv.org/html/2502.10666v1) · [许可](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)
- 第 2、3 节从专家和家庭的有限参与者博弈出发，各组资本同时受组内均值、总体均值和金融约束影响。作者通过随机庞特里亚金原理和前向–后向随机微分方程刻画近似纳什均衡，再将均值过程代回资本和财富方程。第 2.3 节用 Euler–Maruyama 模拟几何布朗运动资本价格，展示 800 周的路径。第 3.3 节加入市场共同冲击，讨论火售放大和缓慢复苏。第 4、5 节分别扩展至多组主体和熵正则化的随机策略。论文的样本为模拟路径，未用历史市场数据估计模型或检验配置收益。
- 每日根据 21 个交易日的含分配对数收益构造三个压力观测。KRE 相对 SPY 下跌表示地区银行压力，LQD 相对 IEF 下跌表示信用压力，SPY 的对数均方根收益衡量大盘波动。各观测用其此前 252 个交易日的均值和样本标准差滚动标准化，截尾至 ±3。专家压力的输入是银行和信用观测的等权均值，广义市场压力的输入是大盘波动和信用观测的等权均值。
- 两个状态每天向各自的输入更新，另加另一状态前一日正压力的 30% 作为反馈。专家压力在目标高于当前状态时按 5 日半衰期调整，其他时候按 20 日调整。广义市场压力按 40 日半衰期调整。专家和市场状态按 60% 与 40% 合成，跨越 0.3、0.8、1.3 三个阈值时，SPY 目标权重依次从 100% 降为 75%、50%、0%，余下配置 BIL。参数是按月度冲击和不对称持续性设定的研究假设。模型省略消费、财富动态、市场出清、连续时间均衡、资本路径模拟和随机策略求解。

## 开源同类实现

作者主页、论文全文与引用页、GitHub、复现包、PyPI 和 QuantConnect／Quantopian 笔记中，原论文直接实现 `none found`。检索词包括 `"2502.10666" github code replication`、`"Heterogenous Macro-Finance Model" Hoang Vu code`、`mean field game macro finance Brunnermeier Sannikov PyPI` 和 `credit spread regime BAA10Y QuantConnect Quantopian`。

- **EconPDEs.jl（MIT）**。阅读 Brunnermeier–Sannikov 示例中的专家资本约束、常态与危机分区，以及用网格和有界根求解恢复资本价格的代码。原论文强调组内、组间互动，本策略将这种传导写成两个递推状态，危机程度决定离散的股票权重。未复制求解器或代码。 [仓库](https://github.com/matthieugomez/EconPDEs.jl) · [示例](https://www.matthieugomez.com/EconPDEs.jl/dev/examples/asset_pricing/brunnermeier_sannikov/) · [许可](https://github.com/matthieugomez/EconPDEs.jl/blob/main/LICENSE.md)
- **Credit Spread Analyzer（MIT）**。阅读信用压力配置代码及其 HMM/GMM 状态模型。参考其用公司债相对国债的表现代理信用风险、显式区分数据可得日和执行日的做法。其配置代码按滞后一日收盘模拟执行，也提供许可数据拼接。本策略使用投资级 ETF 和地区银行、波动观测，采用固定的双状态递推与下次调仓日开盘成交。未复制代码或使用其数据。 [仓库](https://github.com/AndrewFSee/credit-spread-analyzer) · [状态模型](https://raw.githubusercontent.com/AndrewFSee/credit-spread-analyzer/main/src/models/regime.py) · [配置代码](https://raw.githubusercontent.com/AndrewFSee/credit-spread-analyzer/main/src/analysis/leading_indicator.py)
- **Deep-MacroFin（MIT）**。PyPI 搜索命中的相关求解库，提供用神经网络求连续时间均衡的示例。本策略借此核对结构模型的求解范围，市场代理状态由确定性递推更新。未使用该库、代码或模型权重。 [PyPI](https://pypi.org/project/deep-macrofin/)

## 数据、样本与成交

- 使用 yfinance 下载 Yahoo Finance 免费日线与公司行动。SPY 为风险资产，BIL 为防御资产与超额 Sharpe 的参照，KRE、LQD、IEF 仅用于信号。C512 提到的 NFCI 会修订历史，BAA10Y 包含 Moody’s 专有数据，故用可观察的 ETF 行情衡量相应风险。 [NFCI 修订说明](https://www.chicagofed.org/research/data/nfci/current-data) · [FRED BAA10Y 许可说明](https://fred.stlouisfed.org/series/BAA10Y)
- 数据请求区间 2006-07-01 至 2025-12-31。2008 年以前用于预热，回测区间为 2008-01-01 至 2025-12-31 内的交易日。IS 为 2008–2017 年，OOS 为 2018–2025 年，按交易日切分连续净值与日收益。SPY 基准在同一时点初始买入，每月以相同费用假设再投资现金分配。
- `auto_adjust=False`。使用 Yahoo 拆股统一口径的 Open 和 Close，股息及资本利得分配按除息日明列。信号单日总收益为（收盘价＋当日每股分配）除以前收盘价减一。仿真将隔夜持有份额的分配记入除息日现金。现金在下次调仓时可投资，余额不计息。
- 每月首个交易日开盘调仓，使用此前 `execution_lag_sessions: 1` 个交易日的收盘信号。用当日开盘价与当时组合市值计算成交份额。先卖后买，买入金额受扣除成本后的可用现金约束。每笔按成交额计费用 2 bps、滑点 3 bps。换手率按各笔成交额之和除以调仓前开盘组合市值，随后以 252 个交易日年化。成交笔数按标的买卖分别计数。
- 首次运行拉取并缓存 yfinance 返回的原表 CSV，首行记录 UTC 抓取时间。此后复用同日期范围缓存。数据缓存存于本地研究目录。Yahoo 对行情有收录及再分发限制。 [Yahoo Finance 数据提供说明](https://help.yahoo.com/kb/SLN2310.html)

```bash
/workspace/investment-system/strategies/.venv/bin/python strategy.py
```

## 稳健性与前视自查

- `PARAM_COMBOS_TRIED: 5`。默认规格覆盖全样本。其余四组只在 IS 计算，将滚动标准化窗口改为 210 日或 294 日，另分别移除组间反馈、将单边滑点提高至 13 bps。各变体独立地相对于默认规格变动一个参数。输出保留默认规格作为正式结果。
- **信号与成交**。压力状态递推只读取当日收盘及更早数据。月初在开盘时确认当前交易月份，成交目标明确后移。成交份额只使用开盘价，收盘价用于计算当日回报。
- **发布日期**。信号来自美国 ETF 会话收盘价及当日除息分配。ETF 日线随交易时段看到，日线整理延迟由次日开盘执行隔开。输入没有按观察期回填的宏观发布日期。跨期公司行动以除息日记录。
- **拆股与价格调整**。信号用相邻日拆股统一口径价格与实际分配的比率，未读取 `Adj Close` 或未来分配调整因子。自查覆盖 BIL 在 2017-11-30 的拆股事件及价格单位缩放。两次下载存在 `Adj Close` 差异，模型使用的价格和分配一致。
- **IS／OOS**。没有全样本拟合。滚动基准仅用当前观测以前的窗口。正式信号做截断前缀一致性检查，OOS 的状态可继承此前已经形成的滚动历史和仓位。稳健性变体仅接收截至 IS 截止日的数据。

## 已知缺陷与局限

- 无独立非作者审查
- 固定 ETF 组合由研究者事后选择，存在基金幸存和代理选择偏差。行业与标的名单的变化由 ETF 自身的历史价格间接反映。
- IS／OOS 切分为回溯设定，OOS 是时间留出样本。原论文发表于 2025 年，样本包含论文发表之前的历史，缺乏真正的前瞻检验和多市场外部样本。
- 资本配置与火售均衡属于原论文的模拟机制。两个市场压力状态不能识别专家或家庭的真实资本、杠杆、持仓、消费和财富，也没有复现文中的共同布朗冲击、纳什均衡、资本模拟、多主体扩展或有界理性政策。
- LQD 和 IEF 的久期、凸性及流动性会变化，二者的收益差混合利率、信用、ETF 折溢价和流动性成分。KRE 相对 SPY 只是地区银行的价格代理，可能反映行业特有风险。
- Yahoo 日线与公司行动是事后下载的历史快照，可能出现数据更正、拆股口径重述或分配漏报。当前文件不能重现每个历史时点看到的原始行情版本。
- 开盘成交用日线开盘价，假设允许碎股，用固定 bps 估计成本和滑点，并把除息日分配及当日模拟卖出收入立即计为可用现金。未模拟实际付款日与交收、税务、排队、部分成交、压力期点差及市场冲击。BIL 也会波动。
- 月频操作和压力状态平滑可能错过突然的下跌与反弹。固定阈值、单一美国市场和有限危机样本使结果容易受市场结构变化和少数事件影响。

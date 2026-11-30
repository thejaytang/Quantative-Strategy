# REVIEW（Codex 自审）— 780_bayesian_optimization_for_cvar_based_por

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本审查会话与编写会话分开，未编写或修改策略副本。
- 审查时间：2026-11-27 19:53:43 CET（Europe/Oslo）
- 结论：PASS
- 复跑：沿用编排器在审查副本中执行的官方复跑。本会话未再运行策略。命令为 `cd /workspace/codex_runs/quant_burn/review_runs/780_bayesian_optimization_for_cvar_based_por_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。据编排器记录，2026-11-27 19:50:09 CET 开始，退出码 0，耗时 20 秒。日志为 `/workspace/codex_runs/quant_burn/review_runs/780_bayesian_optimization_for_cvar_based_por_self/codex_rerun_logs/rerun_20261127_195030.log`，实算 SHA-256 为 `12dcf46763e03b165942c1952e68dada327bee5beaabb112cafae7f059a7980f`，与 `backtest_results.md:8` 一致。`backtest_results.md:5–7` 记载的是原目录命令和日志路径。副本中随附的 `logs/run_20261127_195009.log`、官方复跑日志及结果页日志区块逐字节一致。

## 数字核对

`backtest_results.md:15–38` 与官方日志逐行一致。`RESULTS_JSON` 内的 IS、OOS、全样本和 SPY 基准字段也分别与日志对应行一致。月份再平衡事件和成交腿分开计数。全样本有 192 次月度再平衡事件及 682 条超过数值阈值的模拟买卖腿，其中 IS 408 条、OOS 274 条。代码按成交前后各资产的开盘市值差计数并汇总，策略确有模拟成交（`strategy.py:184–201`、`strategy.py:228–239`、`strategy.py:244–260`）。以下为官方日志原文。

```text
DATA_FETCHED_AT: 2026-11-27T18:45:07+00:00
PRICE_ADJUSTMENT: Yahoo split-adjusted OHLC, ex-date distributions reinvested at open
ROBUSTNESS (IS ONLY)
BASELINE_IS: {"cagr": 0.020220628913247163, "ann_vol": 0.023237582608524585, "sharpe": 0.8731385210340215, "sharpe_excess": 0.8535584702628491, "max_drawdown": -0.038743441149684865, "total_return": 0.17340870228289518, "turnover": 3.4585211930633233, "n_trades": 408}
confidence=0.925: {"cagr": 0.022313671861951434, "ann_vol": 0.023214174534169806, "sharpe": 0.9622882464385253, "sharpe_excess": 0.9424034384444572, "max_drawdown": -0.03826721994302085, "total_return": 0.1927769928752241, "turnover": 3.392410528602336, "n_trades": 411}
confidence=0.975: {"cagr": 0.017419523019775562, "ann_vol": 0.024022585055060813, "sharpe": 0.7309229338568672, "sharpe_excess": 0.7113825342812974, "max_drawdown": -0.04419599346192027, "total_return": 0.14791901274662989, "turnover": 3.6168032716614826, "n_trades": 407}
minimum_annual_return=0.03: {"cagr": 0.013476834255094383, "ann_vol": 0.018479154283877187, "sharpe": 0.7336881066942865, "sharpe_excess": 0.7073750670121297, "max_drawdown": -0.035327076417175696, "total_return": 0.11286221522709483, "turnover": 2.9794931645747695, "n_trades": 394}
minimum_annual_return=0.05: {"cagr": 0.02343386132784242, "ann_vol": 0.028110176857884445, "sharpe": 0.8381205588199327, "sharpe_excess": 0.821476079416943, "max_drawdown": -0.049240111148472265, "total_return": 0.2032572751736872, "turnover": 3.9944553832096505, "n_trades": 416}
execution_cost_multiplier=3.0: {"cagr": 0.016697625022447538, "ann_vol": 0.02338075959393555, "sharpe": 0.7199757800449715, "sharpe_excess": 0.6998468839424422, "max_drawdown": -0.040769819114845784, "total_return": 0.14142887733512777, "turnover": 3.4575181635799956, "n_trades": 408}
EXACT_LP_IS_MEAN_BO_CVAR_GAP_BPS: 1.0948630414362093
exact_linear_program: {"cagr": 0.020747379002091337, "ann_vol": 0.02305431126651504, "sharpe": 0.9022873732854636, "sharpe_excess": 0.882692663966301, "max_drawdown": -0.04457922260289904, "total_return": 0.17825697039499655, "turnover": 3.1555354688301827, "n_trades": 387}
PARAM_COMBOS_TRIED: 7
LOOKAHEAD_SELF_CHECK: lagged close-only signal window | opening bars size fills | ex-date actions and split-adjusted OHLC | IS prefixes match and variants end in IS
MONTHLY_REBALANCE_EVENTS: 192
INFEASIBLE_FLOOR_FALLBACKS: 6
BENCHMARK_DEFINITION: SPY buy and hold with initial opening fee and slippage
BENCHMARK_IS: {"cagr": 0.1371447086871065, "ann_vol": 0.14627043100611256, "sharpe": 0.9521330344447807, "sharpe_excess": 0.9475673021435426, "max_drawdown": -0.18611090830751553, "total_return": 1.7916528133085863, "turnover": 0.1251237272570868, "n_trades": 1}
BENCHMARK_OOS: {"cagr": 0.14249796920326285, "ann_vol": 0.19456235969308924, "sharpe": 0.7824068872843423, "sharpe_excess": 0.6574714726221578, "max_drawdown": -0.33722737548691073, "total_return": 1.8953133239047792, "turnover": 0.0, "n_trades": 0}
IS: {"cagr": 0.020220628913247163, "ann_vol": 0.023237582608524585, "sharpe": 0.8731385210340215, "sharpe_excess": 0.8535584702628491, "max_drawdown": -0.038743441149684865, "total_return": 0.17340870228289518, "turnover": 3.4585211930633233, "n_trades": 408}
OOS: {"cagr": 0.015027886925523815, "ann_vol": 0.02491872174797141, "sharpe": 0.6110686164181193, "sharpe_excess": -0.3643791632672054, "max_drawdown": -0.09712447613041575, "total_return": 0.1264067976543557, "turnover": 2.071950652655773, "n_trades": 274}
FULL: {"cagr": 0.017622236160083293, "ann_vol": 0.024089935494727776, "sharpe": 0.7372206026271093, "sharpe_excess": 0.2227720257794651, "max_drawdown": -0.09712447613041597, "total_return": 0.32173553867821614, "turnover": 2.765580498043546, "n_trades": 682}
BENCHMARK: {"cagr": 0.13981686585861897, "ann_vol": 0.17208569615860667, "sharpe": 0.8469309352610593, "sharpe_excess": 0.7744895517011835, "max_drawdown": -0.33722737548691073, "total_return": 7.08270958608864, "turnover": 0.06259295799416394, "n_trades": 1}
STATUS: 已回测 / pending review
RESULTS_JSON: {"strategy": "780_bayesian_optimization_for_cvar_based_por", "data_range": {"start": "2010-01-04", "end": "2025-12-31"}, "is": {"cagr": 0.020220628913247163, "ann_vol": 0.023237582608524585, "sharpe": 0.8731385210340215, "sharpe_excess": 0.8535584702628491, "max_drawdown": -0.038743441149684865, "total_return": 0.17340870228289518, "turnover": 3.4585211930633233, "n_trades": 408}, "oos": {"cagr": 0.015027886925523815, "ann_vol": 0.02491872174797141, "sharpe": 0.6110686164181193, "sharpe_excess": -0.3643791632672054, "max_drawdown": -0.09712447613041575, "total_return": 0.1264067976543557, "turnover": 2.071950652655773, "n_trades": 274}, "full": {"cagr": 0.017622236160083293, "ann_vol": 0.024089935494727776, "sharpe": 0.7372206026271093, "sharpe_excess": 0.2227720257794651, "max_drawdown": -0.09712447613041597, "total_return": 0.32173553867821614, "turnover": 2.765580498043546, "n_trades": 682}, "benchmark": {"cagr": 0.13981686585861897, "ann_vol": 0.17208569615860667, "sharpe": 0.8469309352610593, "sharpe_excess": 0.7744895517011835, "max_drawdown": -0.33722737548691073, "total_return": 7.08270958608864, "turnover": 0.06259295799416394, "n_trades": 1}}
```

## 主要问题

1. **中｜固定存续名单带来选择偏差。** 当前仍存续的八只基金被回溯用于整个样本，全期都要求同一名单有有效报价。缺少样本开始时留存的选池依据，以及基金清盘或退市后的处理规则。README 已披露该限制。绩效适用于这份给定名单（`config.yaml:2`、`strategy.py:36–45`、`strategy.py:302–305`、`README.md:26`）。
2. **中｜开盘撮合与分配现金时点是模拟假设。** 买卖双边各按成交名义金额扣单边 2 bp 佣金与 3 bp 滑点，共 5 bp。撮合允许碎股，并假设获得各 ETF 的开盘价，统一用固定费率反映滑点。原仓的除息应收款当日开盘即转为仓位价值，此时可能尚未收到现金，也会影响可用于再平衡的资金。README 已披露这些假设及市场冲击、税费和付款延迟的省略（`config.yaml:10–13`、`strategy.py:86–93`、`strategy.py:184–201`、`strategy.py:215–237`、`README.md:28–29`、`README.md:40`）。
3. **低｜日期校验存在整行漏报盲点。** 代码校验日期有序、唯一，首尾落入容差，且各现有行的报价有效。如果供应商对全部基金同时遗漏一个交易日，校验可以通过，可能把月初成交顺延，或把跨多个交易日的变动当作单日收益。此次未发现由此造成的结果差异（`strategy.py:36–45`、`strategy.py:210–233`）。
4. **低｜README 自查缺少随附的复现记录。** `README.md:35–37` 描述了扰动首个成交日收盘价和拆股尺度检查。入口脚本可直接复核窗口日期检查及 IS 前缀断言，官方日志的 `LOOKAHEAD_SELF_CHECK` 为固定文字。源码和随附日志没有记录上述两项扰动检查的输入与断言结果，本审查以执行路径为依据（`strategy.py:228–237`、`strategy.py:309–324`、`strategy.py:348–349`）。

策略与论文共享受最低预期收益约束的 CVaR 目标和 Matérn 5/2 核参数。README 交代了改动。论文用横截面股票与期权示例、蒙特卡洛情景和两阶段约束加权采集，本实现用同步的滚动 ETF 日总回报、显式线性可行域和单一 CVaR 代理模型。经验 CVaR 从损失最大的情景取上尾，权重非负且合计为一，约束不可行时按配置转入 BIL。公开实验笔记本的损失分位数方向及权重和不等式问题与 README 的描述一致，策略入口没有调用该笔记本（`README.md:7–20`、`strategy.py:96–181`）。[论文第 4、5 节与附录](https://arxiv.org/html/2503.17737v1) · [公开实验笔记本](https://raw.githubusercontent.com/m-rachman/Bayesian-Optimization-for-CVaR-based-Portfolio-Optimization/main/experimentation.ipynb)

## 数据与滞后

运行路径的外部市场数据只有 `yfinance` 提供的 Yahoo Finance 免费公开日线及公司行动字段。缓存中的标的与 `config.yaml:2` 一致，快照时间与日志 `DATA_FETCHED_AT` 一致。代码无 CRSP、WRDS、PERMNO、付费接口、加密资产拉取、券商接口或实盘下单路径（`strategy.py:19–33`、`strategy.py:50–83`、`strategy.py:297–328`）。[yfinance 数据来源说明](https://github.com/ranaroussi/yfinance#legal-stuff) · [yfinance 价格调整文档](https://ranaroussi.github.io/yfinance/advanced/price_adjustment.html)

IS 为 2010-01-04 至 2017-12-29，OOS 为 2018-01-02 至 2025-12-31。变体只接收 IS 截断行情，代码断言同一快照的完整行情与截断行情生成的 IS 前缀完全相同。默认路径跨分界延续持仓，再按日期切分报告。每月只用该次信号可见的数据估计，BIL 超额收益序列仅用于绩效计算。配置在该次运行开始时读取，README 所称的 OOS 结果产生前已定参缺少可核对的研究过程记录（`config.yaml:5–9`、`strategy.py:244–260`、`strategy.py:297–337`、`README.md:27`、`README.md:33`）。

## 第二遍：滞后与幸存者偏差

- **行情到信号。** 单独重读数据到撮合的路径。默认滞后一条交易日行情，成交时取 `i - lag` 处的收盘作为窗口终点，代码拒绝信号日期等于或晚于成交日，并在收盘估值前完成开盘撮合。用于高斯过程拟合的目标值是该历史窗口内候选组合的经验 CVaR，未用未来回报作标签。报价对齐后拒绝非有限值，策略没有前填、后填或插值报价（`strategy.py:36–45`、`strategy.py:56–72`、`strategy.py:86–100`、`strategy.py:112–144`、`strategy.py:228–236`、`strategy.py:271–273`）。
- **发布时间。** 输入只含日线和公司行动。拆股统一使用 Yahoo 已调整口径的价格，代码不再乘拆股比例。以同一比例缩放的相邻价格和现金分配会在收益比率中抵消。除息和资本利得分配按事件日开盘可知、可复投建模，快照不含逐事件公布时间和到账时间，也不能排除历史修订。策略没有财报或宏观发布数据需要加滞后（`strategy.py:33`、`strategy.py:65–72`、`strategy.py:86–93`、`strategy.py:222`、`README.md:29`、`README.md:36–37`）。
- **投资池。** 发行人资料显示八只基金均在预热起点前成立，快照自首个预热行情日即有全池报价，未见上市前行情回填。策略使用基金自身的历史报价，未把现行指数成分回填到历史。存续名单规则本身依赖事后信息，无法凭当时信息重建。清盘基金不会被纳入本样本，也没有当时的退市结算机制（`config.yaml:2–9`、`strategy.py:36–45`、`strategy.py:50–72`、`strategy.py:302–305`、`README.md:26`）。[State Street SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [State Street GLD](https://www.ssga.com/us/en/individual/etfs/spdr-gold-shares-gld) · [State Street BIL](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil) · [iShares 基金目录](https://www.ishares.com/us/literature/brochure/ishares-product-list-en-us.pdf) · [Invesco DBC](https://www.invesco.com/us/en/financial-products/etfs/invesco-db-commodity-index-tracking-fund.html)

## 成交数量检查

**PASS。** 成交日 `i` 先用 `(Open[i] + 当日分配[i]) / Close[i-1]` 将上一收盘持仓市值推进到开盘。`apply_fill` 只接收开盘持仓市值、现金、滞后权重与成本率，以二分法求扣费后目标市值，成交额取目标与原仓开盘市值的差额。模型以市值记账。若将名义金额换算为历史当日股数，用该带符号差额除以当时的未复权开盘价即可。成交量、扣费和剩余现金在这一步确定。当天 `Close[i] / Open[i]` 只在撮合完成后用于估值。因此当日收盘或更晚的价格均未用于此次成交数量、名义金额或目标剩余仓位的求解。SPY 的首笔建仓也经过同一开盘撮合函数（`strategy.py:86–93`、`strategy.py:184–201`、`strategy.py:220–238`）。

## 参数敏感性

主参数为 252 个交易日的回看窗口、95% CVaR 置信水平、4% 年化预期收益下限、月度再平衡及一个交易日的执行滞后、单边 2 bp 佣金和 3 bp 滑点。优化器固定 Matérn 核长度尺度 1.0、噪声方差 `1e-7`、候选抽样预算 256、随机初始点 8、EI 步数 12、种子 780。资产池与不可行时转入 BIL 的规则也会影响结果（`config.yaml:2–28`、`strategy.py:112–144`、`strategy.py:165–176`、`strategy.py:228–235`）。

- **置信水平与收益下限。** 官方日志的默认 IS 年化复合收益约 2.02%，Sharpe 约 0.873。将置信水平设为 92.5% 或 97.5% 时，IS Sharpe 分别约为 0.962 和 0.731，尾部定义变化已明显改变绩效。将收益下限设为 3% 或 5% 时，IS 年化复合收益约为 1.35% 和 2.34%，同时年化波动及换手上升。以滚动均值判断可行性对估计误差敏感，触及边界时可骤然改配 BIL，官方默认路径共触发 6 次。4% 是估计收益约束，默认 IS 与 OOS 的实得年化均低于该设定值（官方日志第 4–8、15、19–20 行，`strategy.py:96–100`、`strategy.py:165–171`）。
- **摩擦与求解误差。** 成本同时升至三倍时，IS 年化复合收益约 1.67%，Sharpe 约 0.720，显示摩擦对低收益路径的影响。相同经验目标下，默认贝叶斯搜索相对线性规划的 IS 可行月份平均 CVaR 高约 1.095 bp，二者换手及成交腿数也有差异。均值只衡量这次样本内的目标函数近似程度。官方日志没有给出窗口长度、时滞、搜索预算、种子或投资池的变体结果，也没有联合敏感性证据（官方日志第 4、9–12 行，`strategy.py:280–294`、`strategy.py:341–346`）。
- **样本外解读。** 默认 OOS 的超额 Sharpe 约为 −0.364，以 BIL 为比较口径，样本外日均超额收益为负。敏感性判断只用官方 IS 变体，未根据 OOS 选择参数。本会话未启动新回测或参数探针（官方日志第 17–22 行，`strategy.py:244–260`、`strategy.py:316–337`）。

## 建议

1. 将入库结果表述为指定 ETF 名单和开盘成交假设下的已回测研究。引用 OOS 表现时同时报告 BIL 超额 Sharpe、SPY 基准和固定存续名单的限制。
2. 后续若要检验投资池选择偏差，先保存起始时点可重建的选池规则与上市、退市记录，再处理退市结算和交易日完整性。保留收盘价扰动和公司行动检查的可重复断言，并独立核对分配公布与现金到账时点。

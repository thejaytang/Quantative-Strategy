# REVIEW（Codex 自审）— 790_goal_based_portfolio_selection_with_ment

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-27 20:01:48 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器于 2026-11-27 19:57:59 CET 在字节副本执行 `cd /workspace/codex_runs/quant_burn/review_runs/790_goal_based_portfolio_selection_with_ment_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，退出码 0，耗时 5 秒。复用日志 `/workspace/codex_runs/quant_burn/review_runs/790_goal_based_portfolio_selection_with_ment_self/codex_rerun_logs/rerun_20261127_195807.log`，实算 SHA-256 为 `a1d97f794854b2903060812fe6b80163b11ca43f507b835df7b8553461adb394`。`backtest_results.md:5–8` 登记的是原目录与归档日志路径，开始时间、耗时、退出码及哈希相符。结果文件内嵌日志和复跑日志逐字节一致。本会话只复用这次官方复跑，未再次执行策略。

## 数字核对

下列各行原样摘自复跑日志第 10–17 行。日志第 19 行的 `RESULTS_JSON` 与策略及基准的六条分段指标一致。`backtest_results.md:9` 的全样本成交数 46 与日志一致，由样本内 29 和样本外 17 构成。成交计数来自现金约束后的非零买卖名义金额，按 ETF 成交方向计数，含建仓、到期停放和周期重启。样本内禁用目标间划转时仍有 24 笔，默认设定的指标和成交数均有变化（`strategy.py:207–222`、`strategy.py:277–289`、`strategy.py:294–308`、`strategy.py:382–383`，复跑日志第 9、12、14、16 行）。

```text
PARAM_COMBOS_TRIED: 5
GOAL_DIAGNOSTICS: {"growth": {"due": 7, "met": 6, "mean_shortfall_fraction": 0.01053737395363825}, "safety": {"due": 8, "met": 2, "mean_shortfall_fraction": 0.0015148830151971993}}
STRATEGY IS: {"cagr": 0.0679825168749475, "ann_vol": 0.0731898556139636, "sharpe": 0.9353611268868022, "sharpe_excess": 0.900175059634586, "max_drawdown": -0.1428955710801495, "total_return": 0.9283596405744707, "turnover": 1.0892893564623267, "n_trades": 29}
BENCHMARK 60% SPY / 40% AGG monthly IS: {"cagr": 0.09244433460049106, "ann_vol": 0.096000742148852, "sharpe": 0.969183360572412, "sharpe_excess": 0.9420635960729917, "max_drawdown": -0.18330713517056452, "total_return": 1.4175955897809942, "turnover": 0.2838901428182746, "n_trades": 240}
STRATEGY OOS: {"cagr": 0.097038335878185, "ann_vol": 0.09350936356733393, "sharpe": 1.0374511510947242, "sharpe_excess": 0.7949171414445456, "max_drawdown": -0.16990796929338237, "total_return": 0.7418534160799457, "turnover": 1.0784134825459293, "n_trades": 17}
BENCHMARK 60% SPY / 40% AGG monthly OOS: {"cagr": 0.10814941671521594, "ann_vol": 0.12443899834881773, "sharpe": 0.887821442584675, "sharpe_excess": 0.7055172440869838, "max_drawdown": -0.21605043037809746, "total_return": 0.8502737105999747, "turnover": 0.23089972867059302, "n_trades": 144}
STRATEGY FULL: {"cagr": 0.07878895165906763, "ann_vol": 0.0814007633005637, "sharpe": 0.9725693563566079, "sharpe_excess": 0.8485732684680132, "max_drawdown": -0.16990796929338203, "total_return": 2.358919827365345, "turnover": 1.085210228391348, "n_trades": 46}
BENCHMARK 60% SPY / 40% AGG monthly FULL: {"cagr": 0.09830845965649315, "ann_vol": 0.10753788760527018, "sharpe": 0.926021426761533, "sharpe_excess": 0.832046704193536, "max_drawdown": -0.216050430378097, "total_return": 3.473213562634222, "turnover": 0.2640154470003414, "n_trades": 384}
```

## 主要问题

1. **中｜固定存续标的。** AGG、SPY、BIL 由配置事后指定，样本覆盖检查要求各基金在起止边界均有报价，代码也没有基金清盘或替换路径。结果只覆盖这三个历史上已成立、全期持续报价的品种，无法量化排除已退市替代品的影响。README 已披露该偏差（`config.yaml:3–6`，`strategy.py:63–74`、`strategy.py:98–108`，`README.md:28`）。
2. **中｜样本外是历史时间切分。** 回测为 2009-01-02 至 2024-12-31，样本内截至 2018-12-31，样本外从 2019-01-02 开始。默认策略先生成一条连续路径再切分，持仓、周期及历史估计窗口延续。四组变体只运行样本内，也没有按评分自动选择默认配置的代码。两个区间都早于论文首发，现有材料无法确认研究者在观察这些历史收益之前已冻结资产及参数（`config.yaml:8–12`，`strategy.py:312–318`、`strategy.py:348–381`，`README.md:25`、`README.md:33`）。[论文版本记录](https://arxiv.org/abs/2506.06654)
3. **中｜目标缺口受执行口径影响。** 动态规划按信号时的财富及不扣执行费用的划转求最优动作。实际到账受隔夜价格变化、手续费、滑点和缩量影响。安全目标按转入 BIL 后的开盘价值判定，增长目标按重配前 SPY 的开盘价值判定，两者均用资金比率达到 1 的硬阈值。安全达标次数对微小缺口敏感，应与平均缺口一起看。余额在周期重启时滚入下一期，目标到期只记录覆盖率，项目支出未从资产中扣除（`strategy.py:128–143`、`strategy.py:207–220`、`strategy.py:260–284`、`strategy.py:321–329`，`README.md:13`）。
4. **低｜README 的求解频率和自检证据。** `README.md:11` 写“模型每月重算”，实际在安全目标到期后的各月跳过求解，直至新周期（`strategy.py:247–271`）。`README.md:35–38` 还记载收盘扰动、截尾重建和默认设定的样本内路径对照。本次提供的脚本入口和日志未展示这些自检的独立断言或输出。本报告以执行路径复核为依据（`strategy.py:332–403`）。
5. **低｜共同缺日无法由校验发现。** 程序核对序列日期有序且唯一、边界覆盖、价格有效、三只 ETF 日期一致。若交易日同时从三份数据缺失，现有校验仍可通过，月初判定和滞后单位会随记录变化。本次缓存的三份日期序列一致（`strategy.py:63–74`、`strategy.py:100–108`、`strategy.py:225–249`）。

论文及 README 对照显示，策略沿用双目标缺口和方向性心理惩罚，将论文的连续时间、多资产权重决策改为固定 ETF 与月度划转。论文以假设的股票收益参数求解 HJB 边界，策略采用滚动估计、双维高斯求积及财富网格递推，并加入 BIL 停放和周期重启。README 明示这些改动。参考实现只出现在代码文档的出处说明中，运行时无对应软件包依赖（`README.md:7–19`，`strategy.py:1–26`、`strategy.py:128–204`、`strategy.py:254–284`）。[论文 v3 第 2 至 4 节](https://arxiv.org/html/2506.06654v3) · [作者边界演示](https://raw.githubusercontent.com/hanbingyan/goaldemo/main/README.md) · [单目标递推源码](https://raw.githubusercontent.com/matimacazaga/goal_based_wealth_management/master/main.py) · [Sepp 参考实现](https://github.com/ArturSepp/GoalBasedAllocation)

## 数据与滞后

- 输入限于免费公开的 Yahoo Finance ETF 日线和公司行动。脚本读本地缓存，缓存缺失时调用 `yfinance.Ticker.history`，使用开盘、收盘、分配与拆并股字段。三份缓存的抓取时间与复跑日志相符。未发现 CRSP、WRDS、PERMNO、付费数据、加密资产抓取、券商接口或实际下单代码（`strategy.py:15–33`、`strategy.py:36–82`、`strategy.py:92–113`，`config.yaml:3–6`）。[yfinance 数据来源](https://ranaroussi.github.io/yfinance/) · [日线接口](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html)
- 手续费单边 1 bp，滑点单边 2 bp，策略和基准同口径。卖出净额增加可用现金，买入按含费用的金额同比缩减。开盘一次性成交、价差及冲击由固定滑点近似，容量和部分成交未单独建模。分配再投资的现金支付间隔、税务和再投资摩擦已在 README 披露为省略项（`config.yaml:35–41`，`strategy.py:207–222`、`strategy.py:233–236`、`strategy.py:277–280`，`README.md:24–29`）。

## 第二遍：滞后与幸存者偏差

- **信号与标签。** 单独沿取数、信号、开盘执行和收盘估值重读。入口强制滞后至少一交易日，正式配置为一日。成交下标为 `i`，仓位估值取 `closes[i-1]`。差分数组的第 `k` 行对应第 `k` 到第 `k+1` 日的收益，历史切片右端为 `signal_index` 且排除该位置，最后一条收益截至信号日收盘。期限后的收益由当时的均值、协方差和固定先验推演，目标达成记录只供输出，未回流到策略。未发现同收盘信号同收盘成交、标签泄漏或未来价格参与当笔成交（`config.yaml:35–36`，`strategy.py:135–159`、`strategy.py:176–198`、`strategy.py:229–230`、`strategy.py:245–289`、`strategy.py:341–342`、`strategy.py:389–393`）。
- **报价填充与发布时间。** 缓存要求有效价格、相同日期索引，执行链没有前向填充、后向填充或使用下一条报价。总回报单位由分配额和当日开盘价按时间递推，当期因子只累计至对应日期。缓存中的 BIL 并股前后已处于同一报价基准（`data_cache/BIL_2007-06-01_2024-12-31.csv:2647–2649`）。输入无宏观或财报发布滞后。公司行动按 Yahoo 的除息日生效，开盘时视金额为已知，并假设当日可立即再投资。只有事后抓取时间，没有逐事件公告时间和历史数据版本，无法核实事后修订或个别记录的实际可得时间。除息日再投资也提前于通常的现金到账。未发现用日后价格构造开盘输入的代码（`strategy.py:36–74`、`strategy.py:85–108`，`README.md:27`、`README.md:36–37`）。
- **成立、退市及成分股。** 发行人资料确认 AGG、SPY 和 BIL 在 2007-06-01 预热开始前均已成立，三份缓存从该日开始，未拼接成立前的指数或用后见的指数成分股重建 ETF。交易阶段固定使用这些基金，不读取指数成员名单。按当时已上市基金固定配置在时间上可执行，若以之后是否存续来筛选则无法在当时执行。代码没有依据当时信息生成候选池或替换清盘基金，README 已披露事后选定存续基金（`config.yaml:3–12`，`strategy.py:63–74`、`strategy.py:98–108`，`README.md:28`）。[AGG](https://www.ishares.com/us/products/239458/ishares-core-us-aggregate-bond-etf-agg) · [SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [BIL](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 信号中的划转比例取自前一交易日收盘。普通划转以该比例乘成交日开盘的来源组合市值，到期停放把对应目标金额转给 BIL。建仓、周期重启及基准调仓均由当日开盘总值生成目标金额。`fill` 以当日开盘总回报单位价格计算原仓位市值、买卖名义额、现金约束和最终持仓单位 `(open_values - sells + buys) / prices`。因此，即使固定信号后单独改变成交日收盘价，成交金额、剩余现金及最终持仓单位仍由相同开盘输入决定。成交日收盘进入当日净值及后续决策（`strategy.py:207–222`、`strategy.py:249–286`）。

## 参数敏感性

- 主要参数包括目标金额与初始权重、安全及增长的到期月份、目标权重及双向惩罚。默认初始资金 8,500，目标 5,000 和 4,000，初始分配 5:4，期限 12 和 24 个月，两目标等权，增长转安全和反向惩罚分别为 0.30 和 0.10。统计及数值参数包括 252 日回看、2% 和 5% 年化对数漂移先验及 75% 收缩权重、每维 61 点且上限为期初预算两倍的网格，以及划转档位、目标边界动作和执行成本（`config.yaml:14–38`，`strategy.py:116–159`、`strategy.py:165–198`）。
- 官方日志共计五组，含默认全样本和四组仅样本内的变体。增长转安全惩罚改为 0.20、0.40 后，所报的样本内收益风险指标和成交数与默认一致，两组变体的目标诊断也完全一样。只观察到该惩罚轴在这两点的汇总指标不变，其余未测试的模型参数仍缺乏稳定性数据（`strategy.py:350–378`，复跑日志第 5–12 行）。
- 样本内费用与滑点加倍后，CAGR 由 6.7983% 降至 6.7638%，安全达标由 1/5 降至 0/5，平均安全缺口由 0.0724% 升至 0.1255%。禁用划转时 CAGR 为 6.8799%，安全达标仍为 1/5，平均安全缺口升至 3.1119%。这些百分比由日志小数换算。达标计数对费用和阈值敏感，划转的样本内贡献主要体现在缩小安全缺口；税费、隔夜变化以及不同期限下的表现仍缺乏独立辨识（复跑日志第 6–12 行）。
- 离散候选动作及择优会让临界状态的划转发生跳变，网格边界会截断极端状态。官方日志未覆盖回看窗口、漂移先验、网格、目标优先级、反向惩罚或周期起点的扰动。全样本仅有 8 个安全到期和 7 个增长到期，目标达成频率的精度有限。参数判断仅依据代码和官方日志，本会话未新增探测、调参或搜索样本外结果（`strategy.py:116–125`、`strategy.py:146–204`、`strategy.py:254–271`，复跑日志第 10–11 行）。

## 建议

1. 入库沿用“已回测”，同时保留固定存续 ETF、历史样本外切分及公告时点不可复原的披露。若要估计资产筛选偏差，预先固定以当时可得信息定义的基金范围，并纳入清盘及替换规则。
2. 记录安全目标到期前的开盘覆盖率、转换后净覆盖率及平均缺口，并在后续研究中按分配支付日核算可用现金，以辨别执行成本和真实目标缺口。
3. 修正 README 的求解频率，把收盘扰动、截尾重建和样本内路径一致性检查的证据与运行记录关联。后续如补做参数检验，先固定少量样本内扰动及评价口径。

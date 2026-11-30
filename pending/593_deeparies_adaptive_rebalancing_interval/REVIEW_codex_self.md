# REVIEW（Codex 自审）— 593_deeparies_adaptive_rebalancing_interval

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。
- 审查时间：2026-11-27 18:38:34 CET（Europe/Oslo）
- 结论：PASS
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/593_deeparies_adaptive_rebalancing_interval_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排器记录的开始时间为 2026-11-27 18:27:56 CET（Europe/Oslo），退出码 0，耗时 14 秒。日志为 `/workspace/codex_runs/quant_burn/review_runs/593_deeparies_adaptive_rebalancing_interval_self/codex_rerun_logs/rerun_20261127_182841.log`，实算 SHA-256 为 `d16acb84ab395392a6054ee23260e7f88e3c6b3d467262b93230340d7e55c958`，与 `backtest_results.md:8` 一致。结果文件元数据列的是原目录命令和日志路径，开始时间、耗时与退出码一致，日志正文逐字节一致（`backtest_results.md:5–8,14–35`）。本会话复用编排器的官方复跑日志，未执行策略。

## 数字核对

结果文件的日志块与官方复跑日志逐字节相同。策略与基准的样本内、样本外和全样本指标也分别与日志末尾的 `RESULTS_JSON` 一致。结果文件摘要及全样本指标均记录 4,770 笔成交，等于样本内 2,034 笔与样本外 2,736 笔之和。代码对单只 ETF 的非零买卖额计数并记录换手，日志也显示不同长度的再平衡间隔，确认模拟组合实际发生调仓（`backtest_results.md:9,14–35`、`codex_rerun_logs/rerun_20261127_182841.log:10,14–20`、`strategy.py:182–197,221–243,260–261`）。

```text
ROBUSTNESS (IS only)
  Default: {"cagr": 0.06374646156473585, "ann_vol": 0.05869999726697874, "sharpe": 1.0822283903367909, "sharpe_excess": 1.0709373337366395, "max_drawdown": -0.08952549066137971, "total_return": 0.6382701797179435, "turnover": 1.6538794652335556, "n_trades": 2034}
  volatility_ratios=[1.0, 1.3]: {"cagr": 0.06352548909644562, "ann_vol": 0.058614930184761986, "sharpe": 1.0801696014088806, "sharpe_excess": 1.0688528759511953, "max_drawdown": -0.09076146537811913, "total_return": 0.635553655410886, "turnover": 1.7908889810637185, "n_trades": 2610}
  volatility_ratios=[1.2, 1.5]: {"cagr": 0.06416569900671365, "ann_vol": 0.05865378093871068, "sharpe": 1.0897539092302766, "sharpe_excess": 1.0784158854653274, "max_drawdown": -0.08861353678560568, "total_return": 0.6434349237150705, "turnover": 1.5584391842644063, "n_trades": 1758}
  weight_drifts=[0.02, 0.05]: {"cagr": 0.0640175964887677, "ann_vol": 0.05860973746504167, "sharpe": 1.0881539549338393, "sharpe_excess": 1.076845512653053, "max_drawdown": -0.0893856600520363, "total_return": 0.6416087682285967, "turnover": 1.7877814507244878, "n_trades": 2322}
  weight_drifts=[0.04, 0.07]: {"cagr": 0.06518841707235845, "ann_vol": 0.058556042807031285, "sharpe": 1.1078852246856763, "sharpe_excess": 1.096519592331154, "max_drawdown": -0.08886454668688848, "total_return": 0.6560939735299725, "turnover": 1.5688855310244065, "n_trades": 1938}
  cost_and_slippage_x2: {"cagr": 0.06234090835729833, "ann_vol": 0.05870221543192106, "sharpe": 1.0596606691553512, "sharpe_excess": 1.048412238687849, "max_drawdown": -0.09050344522971843, "total_return": 0.6210580921485853, "turnover": 1.6527733905063404, "n_trades": 2034}
REBALANCE_GAPS: {1: 420, 2: 13, 3: 11, 4: 6, 5: 130, 6: 21, 7: 17, 8: 19, 9: 9, 10: 12, 11: 11, 12: 11, 13: 10, 14: 10, 15: 13, 16: 9, 17: 8, 18: 6, 19: 8, 20: 50}
LOOK_AHEAD_CHECK: close signals, 1-session lag to opening fills with opening values; market data only; split continuity checked; exact IS-prefix replay passed
PARAM_COMBOS_TRIED: 7
BENCHMARK: Fixed 20-session equal risk contribution
IS: {"cagr": 0.06374646156473585, "ann_vol": 0.05869999726697874, "sharpe": 1.0822283903367909, "sharpe_excess": 1.0709373337366395, "max_drawdown": -0.08952549066137971, "total_return": 0.6382701797179435, "turnover": 1.6538794652335556, "n_trades": 2034}
BENCHMARK IS: {"cagr": 0.06586179143899296, "ann_vol": 0.05902942949237536, "sharpe": 1.1101782010209282, "sharpe_excess": 1.0988032309668523, "max_drawdown": -0.08838661064419029, "total_return": 0.6644753969618071, "turnover": 1.1948340919742388, "n_trades": 606}
OOS: {"cagr": 0.06064093715424712, "ann_vol": 0.0811313090778917, "sharpe": 0.7662907018911279, "sharpe_excess": 0.4671745605480411, "max_drawdown": -0.20708793087608024, "total_return": 0.5997045276903881, "turnover": 1.850086238679111, "n_trades": 2736}
BENCHMARK OOS: {"cagr": 0.056809741044604456, "ann_vol": 0.08229906815477377, "sharpe": 0.7126093671337304, "sharpe_excess": 0.4177591598712174, "max_drawdown": -0.21117792050322115, "total_return": 0.5541693302736377, "turnover": 1.1416303534817687, "n_trades": 606}
FULL: {"cagr": 0.06219333616090661, "ann_vol": 0.07079523518168443, "sharpe": 0.8877549829683613, "sharpe_excess": 0.712197460425851, "max_drawdown": -0.20708793087608224, "total_return": 1.6207482240749012, "turnover": 1.7519340928178029, "n_trades": 4770}
BENCHMARK FULL: {"cagr": 0.06132836517956797, "ann_vol": 0.071601395239673, "sharpe": 0.8671876770928874, "sharpe_excess": 0.6936289981761147, "max_drawdown": -0.21117792050322093, "total_return": 1.58687661295306, "turnover": 1.1682454443329966, "n_trades": 1212}
```

## 主要问题

1. **中｜固定存续基金池限制样本外推断。** 六只配置 ETF 均有评估开始前的报价，但缺少评估起点可复核的纳入规则和当时的候选名单。样本外仍沿用同一事后选定的基金池。README 已披露这一偏差（`config.yaml:2–7`、`strategy.py:299–315`、`README.md:34`）。
2. **中｜开盘成交与现金可用性采用简化假设。** 旧仓在除息日开盘按分配额无摩擦增持，新增价值随即可以参与该次调仓。实际到账可能晚于除息，模拟也假定可在观察开盘价并计算规模后按该开盘价成交，以固定比例计提滑点。假设会影响开盘仓位及可用资金，README 已披露（`strategy.py:156–162,182–197,221–229`、`README.md:32–33,47`）。[发行人的除息与派付日期说明](https://www.ssga.com/us/en/individual/resources/documents/etf-dividend-distributions)
3. **低｜完整交易日缺失可以通过校验。** 校验检查已存在行的报价及首尾日期范围，未与交易所日历核对。若所有标的同时漏掉一个交易日，行号仍连续，风险窗口、成交滞后和年化都会按剩余行计算。此为校验缺口，本次未判定缓存存在此类漏行（`strategy.py:58–68,221–241,246–261,311–315`、`README.md:32`）。
4. **低｜默认参数的预先锁定缺少同期证据。** 代码在本轮先读取默认配置，敏感性分支只接收样本内行情。精确前缀一致性检查支持本次执行的时序，现有材料无法证明 README 所称的参数事先固定早于查看历史样本外结果（`strategy.py:302–309,319–335`、`README.md:41,45`）。

## 数据与滞后

- 数据只来自 Yahoo Finance 免费公开的美元日线及公司行动。代码优先读缓存，缓存缺失时由 `yfinance.download` 获取。配置只包含六只 ETF 和用于超额夏普的 BIL。未见 CRSP、WRDS、PERMNO、加密资产数据请求、付费接口、券商接口或发单路径。BIL 不参与持仓，组合现金按零收益计（`config.yaml:2–3`、`strategy.py:22–25,77–111,156–179,215–231,246–248,299–311`）。[Yahoo Finance 历史行情说明](https://help.yahoo.com/kb/finance/historical-prices-adjusted-close-sln2311.html) · [yfinance 行情接口](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html)
- 手续费 5 bps 加滑点 3 bps，合计每侧 8 bps，分别按卖出与买入的开盘名义额计提。滑点通过现金扣减实现。卖出所得扣费后供买入，必要时按比例缩减买入额（`config.yaml:9–12`、`strategy.py:182–197,302–307`、`README.md:33`）。
- 样本内为 2010–2017 年，样本外为 2018–2025 年。正式路径连续运行后按日期切分，样本外承接原仓位、现金及待执行信号，风险估计继续使用截至各信号日的滚动历史。官方运行的样本内前缀逐项一致断言通过（`config.yaml:4–8`、`strategy.py:165–177,265–270,311–335`、`codex_rerun_logs/rerun_20261127_182841.log:11,20`）。
- 论文用 Transformer 与 PPO 联合选择间隔和权重，并以收盘价比率计区间收益。README 如实描述了本实现的改动，包括波动和权重偏离阈值、等风险贡献、后续开盘执行，以及每天重判阈值所产生的中间调仓间隔。官方日志包含这些中间间隔。代码与 README 的核心信号和成交描述一致（`README.md:7–11,15–21,33`、`strategy.py:156–179,200–241`、`codex_rerun_logs/rerun_20261127_182841.log:10`）。[DeepAries 论文 §3–4](https://arxiv.org/pdf/2510.14985)

## 第二遍：滞后与幸存者偏差

- **信号至成交。** 首笔从评估起点前一交易日取目标。其后收盘仓位偏离与滚动信号在收盘估值后计算，锁定的目标排至 `row + lag`，配置为下一条交易日记录的开盘。收益窗口最晚用到信号日收盘，参考波动窗口再向过去平移。无同日收盘信号同收盘成交，无未来收益标签。价格缺失报错，未对报价以前值或后值填补，`fillna(0)` 用于资本利得分配（`config.yaml:10`、`strategy.py:58–68,98–107,156–179,208–241,302–307`）。
- **可用时点。** 开盘取前收、当日开盘价及除息日分配额。该快照没有逐条公告的时间戳或历史版本，无法逐笔重建开盘时已知的分配额及后续订正。策略按除息生效日入账，也未建模派付滞后。没有财报或宏观数据输入。`auto_adjust=False` 且未读取 `Adj Close`，拆股统一口径下使用相对价格，晚于观察区间的同一拆股缩放因子在比值内相消。拆股连续性检查可发现大跳变，无法覆盖供应商历史修订（`strategy.py:69–74,83–107,156–179`、`README.md:32,39–40`）。[Yahoo Finance 复权说明](https://help.yahoo.com/kb/SLN28256.html)
- **投资池。** 缓存最早一行已含六只配置 ETF 和 BIL 的正开收盘价，早于评估起点。代码用 ETF 行情，不读取或按事后指数成分选股。固定池没有上市后动态纳入、退市或清算处理，也没有证明可在当时复现的候选资格规则。要求配置标的在整个下载区间都有完整价格，使按存续和数据完整度事后选池的风险保留（`data_cache/yahoo_daily_v1_c263ea23febcc448.csv:2–5`、`config.yaml:2–8`、`strategy.py:58–68,94–107,299–315`、`README.md:34`）。

## 成交数量检查

**通过（PASS）。** 对成交日，旧仓先乘以 `(当日开盘价 + 当日分配额) / 前收盘价`。程序用更新后的开盘仓位和现金得到开盘组合价值，以该价值乘已锁定的权重并减去开盘旧仓价值，计算各 ETF 的买卖额。买入缩减只依赖开盘卖出所得、现金及费率。隐含份额变动以净买卖额除以当日开盘价得到。成交日收盘价首次参与仓位更新是在这次成交之后。除息日再投资会改变开盘旧仓基数，但该计算未读取成交日收盘价或更晚价格（`strategy.py:156–162,182–197,208–241`）。

## 参数敏感性

- 主参数为调仓间隔 1/5/20 个交易日、63 日协方差窗口与 20% 对角收缩、20/120 日波动窗口、1.10/1.40 倍波动阈值、3%/6% 权重偏离阈值，以及一日执行滞后和交易摩擦（`config.yaml:9–24`、`strategy.py:165–177,200–205,273–287`）。
- 官方共记录 7 项配置或对照，含默认、4 项单因素阈值扰动、1 项双倍摩擦和固定间隔基准。阈值扰动与双倍摩擦只用样本内数据。波动阈值整体移动 0.10、权重阈值整体移动 1 个百分点时，四项扰动的样本内 CAGR 约为 6.353%–6.519%，成交笔数为 1,758–2,610，年化双边换手为 1.558–1.791 倍。默认分别为约 6.375%、2,034 笔及 1.654 倍。双倍摩擦时 CAGR 降至约 6.234%。这些阈值变动对年化收益影响有限，成交频率和换手反应更明显（`strategy.py:273–287,319–332`、`codex_rerun_logs/rerun_20261127_182841.log:3–12`）。
- 默认策略样本内 CAGR 约 6.375%，固定基准约 6.586%。样本外分别约 6.064% 和 5.681%，全样本约 6.219% 和 6.133%。优势随样本段反转，且全样本差距较小。日志没有覆盖窗口、收缩、间隔组合或执行滞后的扰动，对这些参数的稳健性暂无判断。本会话仅据官方日志和代码判断，未新增探测、调参或筛选样本外结果（`config.yaml:13–24`、`strategy.py:273–287,319–332`、`codex_rerun_logs/rerun_20261127_182841.log:14–19`）。

## 建议

将入库结论限定在已回测的固定 ETF 池及开盘执行假设。后续可保留带日期的基金池与默认参数记录，核对交易所日历，以宣告时间及派付日分别建模分配应收和可用现金。评估自适应调仓的增量时，保持相同执行条件下的固定间隔基准。

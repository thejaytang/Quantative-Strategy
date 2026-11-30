# REVIEW（Codex 自审）— 964_mean_variance_hybrid_portfolio_optimizat

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话审查编排器提供的副本，策略由另一会话编写。
- 审查时间：2026-11-28 15:19:46 CET (UTC+0100)，Europe/Oslo
- 结论：PASS
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/964_mean_variance_hybrid_portfolio_optimizat_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排器记录开始于 2026-11-28 15:15:41 CET（Europe/Oslo），耗时 4 秒，退出码 0，已回测。日志路径为 `/workspace/codex_runs/quant_burn/review_runs/964_mean_variance_hybrid_portfolio_optimizat_self/codex_rerun_logs/rerun_20261128_151630.log`，实测 SHA-256 为 `680641099cd5a36e5f88d8abc256e2c08362f332b2bd8670692e2c49ae282b79`。日志内容和数值与 `backtest_results.md` 的摘要及内嵌日志一致。报告的归档路径与编排器执行副本的路径不同。本会话复用这次官方复跑日志，未再次执行策略。

## 数字核对

官方复跑日志与报告内嵌的 18 行逐字节一致，副本内 `logs/run_20261128_151541.log` 也相同。`RESULTS_JSON` 中的三段策略指标和全样本基准与前列对应指标一致，报告页首全样本成交数也一致。成交计数来自每次调仓实际记入模拟账本的非零买卖金额，样本内 174 笔、样本外 165 笔，合计 339 笔。SPY 基准在样本首日建仓一次，样本外延续持有。见 `backtest_results.md:9`、`strategy.py:190`、`strategy.py:246`、`strategy.py:301`、`strategy.py:312`。

```text
RUN_STATUS: 已回测
PARAM_COMBOS_TRIED: 7
IS (2009-01-02 to 2017-12-29): {"cagr": 0.04255094819173855, "ann_vol": 0.08322057876273663, "sharpe": 0.542441409524245, "sharpe_excess": 0.5336250464176348, "max_drawdown": -0.19745135173393247, "total_return": 0.45432056228944817, "turnover": 3.848787361667856, "n_trades": 174}
BENCHMARK SPY IS: {"cagr": 0.14168292762130763, "ann_vol": 0.1570081823770143, "sharpe": 0.922697206665067, "sharpe_excess": 0.9167343694400363, "max_drawdown": -0.2713170030935488, "total_return": 2.2902166488051257, "turnover": 0.11120267680729172, "n_trades": 1}
OOS (2018-01-02 to 2025-12-31): {"cagr": 0.027439683866379738, "ann_vol": 0.08504500564339687, "sharpe": 0.36096826548309713, "sharpe_excess": 0.07547826525968478, "max_drawdown": -0.19281473579021147, "total_return": 0.24113043840769377, "turnover": 3.696967290787937, "n_trades": 165}
BENCHMARK SPY OOS: {"cagr": 0.12502034380897498, "ann_vol": 0.17057924591785162, "sharpe": 0.7762449710068462, "sharpe_excess": 0.6337420631105697, "max_drawdown": -0.3000242171647681, "total_return": 1.5601647893044732, "turnover": 0.0, "n_trades": 0}
FULL (2009-01-02 to 2025-12-31): {"cagr": 0.03541664478276352, "ann_vol": 0.08407490298832507, "sharpe": 0.4561338197176437, "sharpe_excess": 0.3157767769342207, "max_drawdown": -0.19745135173393247, "total_return": 0.8050015170596336, "turnover": 3.7773864817474823, "n_trades": 339}
BENCHMARK SPY FULL: {"cagr": 0.1338160068086951, "ann_vol": 0.16351214005945536, "sharpe": 0.850158334585025, "sharpe_excess": 0.7772963296472349, "max_drawdown": -0.3000242171647679, "total_return": 7.423496813454312, "turnover": 0.058904130722290865, "n_trades": 1}
```

样本外策略的波动和回撤幅度低于 SPY 基准，年化收益和相对 BIL 的超额夏普也低于基准。日志支持对这段历史样本的描述。

## 主要问题

1. **中｜除息日提前释放可用现金。** 模拟在开盘调仓之后按隔夜份额将除息分配直接计入现金。遇到支付日晚于后续调仓日，尚未到账的款项会进入该次调仓的买入预算。SPY 发行人披露的常规除息和支付安排确有跨月间隔。影响方向和幅度无法从汇总日志量化。见 `strategy.py:182`、`strategy.py:211`、`strategy.py:219`、`README.md:52`。[State Street SPY 产品披露文件第 8 节](https://www.ssga.com/library-content/products/fund-docs/etfs/apac/au/pds/product-disclosure-statement-au-en-spy.pdf)
2. **中｜事后固定 ETF 池。** 策略从头到尾使用四只事后选定、持续存续的 ETF，并要求其历史价格面板完整。样本外切分后仍使用同一名单，结果的适用范围限于这组事后选定的标的。见 `config.yaml:2`、`strategy.py:95`、`strategy.py:252`、`README.md:49`。
3. **中｜开盘成交与资金使用简化。** 模型用各 ETF 的开盘价同步估值、算量并充当成交基价，允许小数份额和立即使用卖出所得。观察到开盘价后能否按该价完成全部成交是模拟假设，固定滑点也无法反映规模、流动性或部分成交。见 `strategy.py:173`、`strategy.py:182`、`strategy.py:215`、`README.md:52`。
4. **低｜首日超额收益的计量区间不同。** 策略与 SPY 基准均从样本首日开盘建仓，首日组合收益为含建仓摩擦的开盘至收盘收益。`sharpe_excess` 当天减去的 BIL 收益从前一收盘起算。样本内和全样本各包含这个首日区间差异。见 `strategy.py:110`、`strategy.py:202`、`strategy.py:222`、`strategy.py:231`、`strategy.py:303`。
5. **低｜报告的运行路径和审查文件名需区分。** `backtest_results.md` 记载入库目录中的命令和日志路径，编排器提供的是副本内执行的命令和复跑日志。报告所列审查文件名为 `REVIEW_codex_self.md`，本次按任务指定写入 `REVIEW_OUT.md`。这些元数据差异不影响已匹配的 SHA-256、退出码和数值。见 `backtest_results.md:4`、`backtest_results.md:5`、`backtest_results.md:7`、`backtest_results.md:8`。

## 数据与滞后

- **来源。** 唯一行情获取路径是用 yfinance 从 Yahoo Finance 免费公开接口读取 SPY、EEM、IWM、BIL 的日线及公司行动，缓存存在时直接读取 CSV。缓存采集时间与日志首行一致。模拟只消费开盘、收盘以及除息分配字段。代码无 CRSP、WRDS、PERMNO、加密货币行情获取或付费数据接口，成交仅在本地模拟账本记账，无经纪接口或订单提交代码。见 `config.yaml:2`、`strategy.py:41`、`strategy.py:44`、`strategy.py:79`、`strategy.py:92`、`strategy.py:196`。[yfinance 数据源文档](https://ranaroussi.github.io/yfinance/index.html)
- **可用时间及摩擦。** 收盘加除息分配构成当日收益，最早用于下一交易日的开盘目标。输入只有市场日线及公司行动，无宏观或基本面公告字段。开盘成交按单边成交名义额扣 2 bps 成本和 3 bps 滑点，卖出净收入扣费、买入总支出加费，现金不足时按比例缩量，与 README 披露一致。见 `config.yaml:11`、`strategy.py:102`、`strategy.py:156`、`strategy.py:175`、`strategy.py:182`、`strategy.py:197`、`README.md:27`。
- **样本切分。** 样本内为 2009-01-02 至 2017-12-29，样本外为 2018-01-02 至 2025-12-31。六个变体的信号数据和模拟日期均截在样本内。默认配置从 YAML 直接读取，代码没有利用样本内排名或样本外指标来替换参数。默认策略连续模拟后按日期计算分段指标，样本外承接此前仓位。切分日期和 ETF 名单属于事后研究设定。见 `config.yaml:6`、`strategy.py:268`、`strategy.py:283`、`strategy.py:298`、`strategy.py:307`、`README.md:44`、`README.md:50`。
- **论文与 README。** 实现与 README 的月度网格、BIL 超额收益、均值收缩、方差惩罚及指数谱积分相符。原论文第 2 节定义谱风险和 VaR，第 3 节求连续时间投资策略，第 4 节用校准后的模型进行数值模拟。当前实现是基于 ETF 历史日收益的滚动离散改写，未复现论文的终值约束、连续时间解和模拟实验，README 已明示。见 `README.md:9`、`README.md:11`、`README.md:13`、`strategy.py:114`、`strategy.py:137`、`strategy.py:159`。[原论文 v2](https://arxiv.org/abs/2303.15830v2)

## 第二遍：滞后与幸存者偏差

- **时点。** 沿行情、窗口、成交重新读了一遍。开收盘缺值会报错，价格无前填或后填。置零只用于缺失的现金分配。收益以昨日收盘为分母，`fill_row - lag` 截断情景窗口，默认滞后一交易日。样本外逐月使用当时已完成的窗口，无未来标签或全样本拟合。模拟先开盘成交，再按隔夜份额记入当日分配，最后用当日收盘估值。`Adj Close` 未使用，若拆股仅统一缩放历史价格和每份分配，则该缩放会在收益率和按金额配仓中抵消。单次事后快照无法证明历史数据在次日开盘前的具体发布时间和当时版本，分配的发布延迟或事后修订无法排除。支付延迟还会影响可用资金。见 `strategy.py:92`、`strategy.py:102`、`strategy.py:110`、`strategy.py:156`、`strategy.py:162`、`strategy.py:211`、`strategy.py:222`、`README.md:43`、`README.md:53`。
- **标的。** 四只基金在预热前均已成立，缓存从 2007-07-02 起至样本末日所列各日期均有四只基金的有效开收盘价，未使用成立前的替代报价。代码只交易固定 ETF，不读取历史或当前指数成分。相同名单在当时可以被指定，但没有当时留下的选取证据、逐期入选规则或退市清算和替换分支。要求整个样本的数据齐全无法作为当时可执行的筛选条件。幸存者偏差仍在，回测未检验退市情形。见 `config.yaml:2`、`strategy.py:95`、`strategy.py:252`、`strategy.py:269`、`README.md:49`。[SPY 发行人资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [BIL 发行人资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil) · [EEM 发行人资料](https://www.ishares.com/us/products/239637/ishares-msci-emerging-markets-etf) · [IWM 发行人资料](https://www.ishares.com/us/literature/fact-sheet/iwm-ishares-russell-2000-etf-fund-fact-sheet-en-us.pdf)

## 成交数量检查

**通过。** `simulate` 在开盘将原持仓、现金、当日 `Open` 和滞后的目标传给 `rebalance`（`strategy.py:211`、`strategy.py:215`）。已有仓位用当日开盘价计值，目标名义额为目标权重乘开盘组合市值，减去已有仓位市值得到买卖差额（`strategy.py:175`）。买入缩量来自开盘前现金及卖出净收入，最终份额由净名义额除以当日开盘价得出，包括 BIL 的目标份额（`strategy.py:182`、`strategy.py:190`）。成交日的分配随后记账，收盘价只用于日终估值和收益计算。成交日收盘或更晚价格没有进入当次成交数量、名义额或残余仓位计算（`strategy.py:219`、`strategy.py:222`）。

## 参数敏感性

默认按月调仓，目标滞后 1 个交易日，使用 252 日窗口和 20 格权重网格（步长 5 个百分点），均值向零收缩 25%，方差厌恶系数 6（目标中的方差系数为 3），谱风险惩罚 0.020，指数谱衰减 10。VaR 变体用 10% 左尾。成本和滑点影响开盘现金预算。以下只解读官方日志的默认样本内结果及六组样本内扰动。见 `config.yaml:11`、`config.yaml:15`、`config.yaml:23`、`strategy.py:137`、`strategy.py:168`、`codex_rerun_logs/rerun_20261128_151630.log:3`。

- **窗口在已测扰动中最敏感。** 改用 210 或 294 日后，样本内年化收益从默认 4.26% 降至 3.09% 或 3.43%，超额夏普从 0.534 降至 0.365 或 0.473。短窗口的年化周转由 3.85 升至 5.23 且回撤加深，长窗口的回撤幅度缩小。见 `codex_rerun_logs/rerun_20261128_151630.log:6`、`codex_rerun_logs/rerun_20261128_151630.log:7`、`codex_rerun_logs/rerun_20261128_151630.log:12`。
- **尾部规格改变收益与风险取舍。** 谱风险系数为 0.015 或 0.025 时，样本内年化收益分别为 4.42% 和 3.99%，超额夏普分别为 0.506 和 0.560。改用 VaR，年化收益为 4.48%，超额夏普为 0.521。增大谱风险惩罚在该样本内降低波动和回撤幅度，同时降低收益。见 `codex_rerun_logs/rerun_20261128_151630.log:4`、`codex_rerun_logs/rerun_20261128_151630.log:5`、`codex_rerun_logs/rerun_20261128_151630.log:8`。
- **摩擦及未覆盖的参数。** 成本、滑点同时翻倍时，样本内年化收益为 4.05%，超额夏普为 0.510，均低于默认。网格、均值收缩、方差厌恶、谱衰减、调仓频率和信号滞后的敏感性仍未知。离散网格下对情景评分取最大值，接近的候选可能因微小估计变化而切换。此次无需额外探测，未重跑、改参或按样本外指标选参。见 `codex_rerun_logs/rerun_20261128_151630.log:9`、`config.yaml:23`、`strategy.py:163`、`strategy.py:169`。

## 建议

- 把除息应收分配与可用现金区分，按实际支付日释放购买力。对齐样本首日 BIL 与组合的收益计量区间。
- 保存带时间戳的名单选择依据和公司行动版本。若将结论推广至 ETF 类别，使用当时可识别的标的池及明确的成立、清算和替换规则。
- 将正式复跑的执行路径与入库归档路径分别记录，并修正报告中的审查文件名。保留现有参数对照和其样本内范围。

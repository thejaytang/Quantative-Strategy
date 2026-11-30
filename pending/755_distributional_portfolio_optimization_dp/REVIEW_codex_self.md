# REVIEW（Codex 自审）— 755_distributional_portfolio_optimization_dp

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本审查会话未编写该策略副本。
- 审查时间：2026-11-27 19:46:19 CET（Europe/Oslo）
- 结论：PASS
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/755_distributional_portfolio_optimization_dp_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排器于 2026-11-27 19:42:04 CET（Europe/Oslo）启动，耗时 26 秒，退出码 0，状态为已回测。日志为 `/workspace/codex_runs/quant_burn/review_runs/755_distributional_portfolio_optimization_dp_self/codex_rerun_logs/rerun_20261127_194240.log`，实算 SHA-256 为 `3049df71c1b639f3231ee802c367fb2429cd6d7e7f0b901d1d1194fa8cd0219c`。本会话复用该官方日志。运行时间、退出码、摘要和结果与 `backtest_results.md:6–33` 一致。`backtest_results.md:5–7` 的命令和日志路径指向原目录，编排器提供的执行位置为审查副本。

## 数字核对

`backtest_results.md:15–33` 的代码块与官方日志逐字节一致，审查副本内的 `logs/run_20261127_194204.log` 内容也相同。`RESULTS_JSON` 和六行分期指标一致。正式规格样本内 878 笔、样本外 562 笔、全期 1440 笔，符合结果记录。程序按标的统计超过开盘组合价值阈值的实际模拟仓位变动，并要求样本内外均有成交（`strategy.py:162–169`、`strategy.py:229–230`、`strategy.py:298–304`）。

```text
IS: {"cagr": 0.08254360104398106, "ann_vol": 0.14084680816699782, "sharpe": 0.6336121181431126, "sharpe_excess": 0.4879452592062, "max_drawdown": -0.17019476448728588, "total_return": 0.26743625932360127, "turnover": 2.0454299861136107, "n_trades": 878}
BENCHMARK IS: {"cagr": 0.09828839838779158, "ann_vol": 0.14854313204493855, "sharpe": 0.7054897927107912, "sharpe_excess": 0.5673258455089056, "max_drawdown": -0.19793516652273457, "total_return": 0.32331875922377873, "turnover": 0.856035274090131, "n_trades": 900}
OOS: {"cagr": 0.1644916053599348, "ann_vol": 0.144313092318192, "sharpe": 1.1274329718257845, "sharpe_excess": 0.8095456352367214, "max_drawdown": -0.17045964255586576, "total_return": 0.3544027673943193, "turnover": 2.107031393879473, "n_trades": 562}
BENCHMARK OOS: {"cagr": 0.16832926266688397, "ann_vol": 0.13504919716587332, "sharpe": 1.2195495918916432, "sharpe_excess": 0.8799295219326098, "max_drawdown": -0.153393484165406, "total_return": 0.3633089212800662, "turnover": 0.57107934245407, "n_trades": 600}
FULL: {"cagr": 0.11460704358785034, "ann_vol": 0.14220426345664497, "sharpe": 0.8341991949367034, "sharpe_excess": 0.6186536423500305, "max_drawdown": -0.17045964255586532, "total_return": 0.7166191771237975, "turnover": 2.070070549219955, "n_trades": 1440}
BENCHMARK FULL: {"cagr": 0.1257862483443839, "ann_vol": 0.14325504193349065, "sharpe": 0.8987961166235915, "sharpe_excess": 0.6848191323647912, "max_drawdown": -0.19793516652273457, "total_return": 0.8040922701470361, "turnover": 0.7420529014357067, "n_trades": 1500}
```

## 主要问题

1. **中｜应收股息提前用于调仓。** 程序在除息日开盘前将旧仓位的现金分配加到可用现金，随后按这笔现金求成交量，投资约束因此未考虑支付时差。缓存中 MCD 的 2024-06-03 除息日与调仓日重合，发行人公告的支付日是 2024-06-17。`README.md:28`、`README.md:41` 已披露这一简化。`strategy.py:153–165`、`strategy.py:200–207`。[麦当劳股息公告](https://mcdonalds.mediaroom.com/2024-05-22-McDONALDS-ANNOUNCES-QUARTERLY-CASH-DIVIDEND)
2. **中｜分拆收益由供应商价格近似。** 缓存把 MRK、IBM、MMM 和 HON 的业务分拆列入 `Stock Splits`，程序校验该字段，但收益与持仓只使用供应商价格和现金分配。以样本外调仓日 2024-04-01 为例，3M 股东当日获得 Solventum 股份，模拟没有子公司持仓或对应变现流水，结果依赖母股价格折算口径。`README.md:28` 的分拆说明范围应覆盖样本外。`strategy.py:43`、`strategy.py:80–92`、`strategy.py:200–207`、`strategy.py:277–283`。[3M 分拆公告](https://investors.3m.com/news-events/press-releases/detail/1835/3m-completes-spin-off-of-solventum)、[Honeywell 分拆公告](https://investor.honeywell.com/news-releases/news-release-details/honeywell-completes-spin-solstice-advanced-materials)
3. **中｜样本外证据限于历史留出。** 代码只在样本内跑变体，正式规格按同一配置滚动并在分界延续仓位。样本外区间结束于论文公开前，交付材料未提供规格在观察样本外结果之前冻结的记录。同期等权在样本外的 CAGR、夏普和最大回撤均优于正式规格。`config.yaml:8–17`、`strategy.py:234–239`、`strategy.py:292–302`、`README.md:37`。[论文提交记录](https://arxiv.org/abs/2605.30464)
4. **低｜开盘成交和日历均有近似。** 模拟以各股当日开盘价同时定量及成交，采用可分割份额和固定滑点，未模拟开盘竞价、部分成交或冲击。程序用现有行情行识别月初，现有行的缺值会报错，所有标的同时缺失的整日未与交易所日历交叉核验，可能使成交日期顺延。README 披露了执行近似，并记载作者对本次缓存做过日历核对。`strategy.py:80–92`、`strategy.py:153–169`、`strategy.py:173–185`、`README.md:36`、`README.md:41`。

## 数据与滞后

- **数据来源。** 策略唯一行情下载入口是 `yf.download`，使用无需付费订阅或用户密钥的 Yahoo Finance 日线及公司行动，也可直接读取本地缓存。请求范围为配置股票与 BIL。DIA 的 SEC 年报是固定名单的公开来源。代码没有 CRSP、WRDS、PERMNO、加密货币数据请求、券商 API 或下单路径。BIL 日收益只进入超额夏普计算。`config.yaml:2–6`、`strategy.py:46–75`、`strategy.py:213–226`、`strategy.py:247–248`、`strategy.py:277–283`。[yfinance 文档](https://ranaroussi.github.io/yfinance/)、[SEC 年报](https://www.sec.gov/Archives/edgar/data/1041130/000119312520321524/d41971dn30d.htm)
- **收益、执行与费用。** 当日日收益使用当日收盘价、当日除息分配和前一收盘价。月末收盘信号默认滞后一交易日，按次月首个交易日的开盘价定量和模拟成交。交易成本和滑点各 5 个基点，合计 10 个基点，按买卖绝对成交金额扣现金，含首次建仓。月度同池等权使用同一执行口径。`config.yaml:18–21`、`strategy.py:153–169`、`strategy.py:176–192`、`strategy.py:277–283`、`strategy.py:298–300`、`README.md:26–28`。
- **与论文及 README 对照。** 代码使用日频 Ledoit–Wolf 收缩协方差、条件均值后验和共享运输预算的 Wasserstein-2 均值–方差目标，符合 README 描述的简化规格。论文股票实验采用月频与联合均值、协方差后验。README 的收盘扰动及样本内截断属于作者自查描述，官方日志仅提供结果与检查摘要。本会话依据源码复核执行路径。`strategy.py:107–150`、`README.md:10–14`、`README.md:34–37`。[论文第 11.1 节](https://arxiv.org/html/2605.30464v1)

## 第二遍：滞后与幸存者偏差

- **信号与成交。** 沿执行路径重读，`signal_row = month_open - 1`，`fill_row = signal_row + lag`，且 `lag` 强制至少为 1。窗口止于信号日，收益用 `shift(1)` 取得前收盘价。没有未来收益标签，也没有用全样本统计量估计逐月权重。程序先按开盘价调仓，再按当日收盘价估值。未发现同日收盘信号以同一收盘成交。`strategy.py:115–122`、`strategy.py:176–192`、`strategy.py:200–209`、`strategy.py:253–255`、`strategy.py:277–283`。
- **缺价与可用时点。** 输入按日期排序，发现已有行中缺失行情就终止，代码未对报价作前填或回填。信号不使用需滞后发布的宏观或财务字段。股息在除息日计入信号收益，当日开盘前计入现金的局限见第 1 项。行情及公司行动只有事后缓存快照，缺少逐条历史发布时间和订正记录。普通拆股的单位换算可在价值和收益比率中抵消，业务分拆的经济处理见第 2 项。`strategy.py:55–89`、`strategy.py:189–192`、`strategy.py:200–207`、`strategy.py:277–290`、`README.md:35`、`README.md:41`。
- **股票池与 ETF。** 逐项对照 SEC 年报，配置等于其 2020-10-31 普通股持仓市值前 25 名。申报于 2020-12-18 获 SEC 接收，早于 2020-12-31 首次信号。名单从这一公开时点固定，代码不读取今日指数成分，不按未来存续剔除或补入个股。仍有单时点指数和价格权重筛选，且全期完整报价要求会使遇到停牌缺价或退市的其他区间中止。程序没有退市补偿。DIA 只提供持仓快照。BIL 自 2007-05-25 上市，早于预热期，缓存覆盖官方区间，且只用于报告超额夏普。`config.yaml:2–10`、`strategy.py:80–89`、`strategy.py:247–252`、`strategy.py:277–286`、`README.md:25–26`。[SEC 持仓表](https://www.sec.gov/Archives/edgar/data/1041130/000119312520321524/d41971dn30d.htm)、[SEC 申报时间](https://www.sec.gov/Archives/edgar/data/1041130/000119312520321524/0001193125-20-321524.txt)、[BIL 基金资料](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** `simulate` 将成交日的 `opens[row]` 传入 `open_rebalance`。后者用旧仓位乘该开盘价、加现金得到调仓前净值，求解扣除成交成本后的投资规模，再以同一开盘价除出新份额，并用份额差和该开盘价计算每笔名义金额。正式策略与等权基准均走这条路径。成交日收盘价仅在更新仓位后用于日终净值和逐日收益，不进入当次份额、成交金额或目标剩余金额的计算。现金含除息日应收股息，属于前述结算近似。`strategy.py:153–169`、`strategy.py:197–209`、`strategy.py:298–300`。

## 参数敏感性

主参数是 252 交易日估计窗口、风险厌恶 5、后验分位 0.95、半径倍率 1、月频再平衡、滞后 1 个交易日和成本、滑点各 5 基点。Sobol 的幂次 12 和种子 755 控制半径近似。正式日志的 `PARAM_COMBOS_TRIED: 7` 包含默认规格及六个样本内单项变体（`config.yaml:11–25`、`strategy.py:256–262`、`strategy.py:287–299`）。以下指标均由官方日志四舍五入，本会话没有发起新回测或探针。

- 正式规格样本内夏普约 0.634。窗口改到 231 或 273 日时约为 0.628 或 0.636，局部窗口敏感性较小。成本提高至 15 基点并保留 5 基点滑点时，夏普约 0.619，说明这一级别的成本上调会削弱结果。官方日志第 4、5、9、13 行。
- 半径倍率 0.75 和 1.25 的样本内夏普约为 0.602 和 0.649，年化双边换手约为 2.639 和 1.655。半径为零时夏普约 0.282、波动约 0.219、年化双边换手约 8.276，显示结果尤其依赖是否施加半径惩罚。官方日志第 6–8、13 行。
- 六个变体仅覆盖一个样本内区间的单项扰动，对风险厌恶、后验分位、整体参数交互、执行滞后及其他市场阶段的稳健性仍无结果。正式样本外日志只包含默认规格与等权。`strategy.py:256–262`、`strategy.py:292–310`。

## 建议

- 现金账本按除息日确认应收、支付日增加可动用现金。对分拆记录实际获配份额及其持有或处置规则，保留事件生效时点与当时可用的价格记录，并在说明中覆盖样本外事件。
- 用交易所日历检查整体缺日，补充对停牌、退市和证券代码变更的处理。保留可追溯的行情快照和公司行动时点，便于复核单次调仓。
- 保持本次历史留出的解释口径。后续先固定当前规格并记录配置时间，再与同口径等权比较前瞻期间的结果。

# REVIEW（Codex 自审）— 924_a_robust_stochastic_control_problem_with

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写该策略副本。
- 审查时间：2026-11-28 06:27:27 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用编排器的官方日志，本会话未启动新回测。编排器报告命令为 `cd /workspace/codex_runs/quant_burn/review_runs/924_a_robust_stochastic_control_problem_with_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。开始于 2026-11-28 06:16:08 CET（Europe/Oslo），耗时 3 秒，退出码 0。日志位于 `/workspace/codex_runs/quant_burn/review_runs/924_a_robust_stochastic_control_problem_with_self/codex_rerun_logs/rerun_20261128_061621.log`，实算 SHA-256 为 `7dbd7d48eb3ff9a53b493bd5e47959160ca487c91e89954dd277908b551fe332`。摘要和日志正文与 `backtest_results.md` 一致，运行路径记录存在差异，见下文。

## 数字核对

官方日志与 `backtest_results.md:15–34` 的整个日志块及副本内的 `logs/run_20261128_061608.log` 逐字节一致。逐项核对了策略和基准的分段指标、`RESULTS_JSON`、敏感性基线及配置数。策略样本内 313 笔、样本外 211 笔，合计 524 笔，与 `backtest_results.md:9` 一致。程序按有实质名义金额的单只 ETF 买卖计数，并要求两段均有模拟成交（`strategy.py:257–265,316–317,418–421`）。

```text
IS: {"cagr": 0.056500499533453485, "ann_vol": 0.08525885583875598, "sharpe": 0.6874829475797878, "sharpe_excess": 0.6588826998497349, "max_drawdown": -0.14121500581390978, "total_return": 0.7310841624826385, "turnover": 3.2723092483226615, "n_trades": 313}
BENCHMARK IS: {"cagr": 0.03826170443026711, "ann_vol": 0.07055773393634364, "sharpe": 0.5674832726223182, "sharpe_excess": 0.5316229796124596, "max_drawdown": -0.15722270108111458, "total_return": 0.4548208543741068, "turnover": 0.41578682513189913, "n_trades": 600}
OOS: {"cagr": 0.1322503664649881, "ann_vol": 0.11117745708140302, "sharpe": 1.1732460245195495, "sharpe_excess": 0.9458981084375538, "max_drawdown": -0.16429005554285536, "total_return": 1.380899477730289, "turnover": 3.5598021343095523, "n_trades": 211}
BENCHMARK OOS: {"cagr": 0.09498464432745135, "ann_vol": 0.08165961776446742, "sharpe": 1.1522478230546847, "sharpe_excess": 0.8422808278463187, "max_drawdown": -0.14921149651368615, "total_return": 0.884649864218533, "turnover": 0.3362495343076523, "n_trades": 420}
FULL: {"cagr": 0.08704530541783773, "ann_vol": 0.09678445103836224, "sharpe": 0.9110652166247347, "sharpe_excess": 0.7888422595001824, "max_drawdown": -0.16429005554285525, "total_return": 3.121537378362077, "turnover": 3.390641212620353, "n_trades": 524}
BENCHMARK FULL: {"cagr": 0.06124407392301334, "ann_vol": 0.07533503232412493, "sharpe": 0.8268135754971159, "sharpe_excess": 0.668691321115428, "max_drawdown": -0.15722270108111458, "total_return": 1.741827925658436, "turnover": 0.3830493059900202, "n_trades": 1020}
PARAM_COMBOS_TRIED: 7
```

## 主要问题

1. **中｜事后选池与回顾性样本外。** 五只基金固定且都覆盖完整样本，README 明示名单为事后选定。等权基准使用同一批基金，比较仍受共同选池影响。样本外期间的滚动计算和分段报告成立，但本次材料无法佐证参数及候选选择在研究过程中从未参考样本外结果（`config.yaml:2–7`，`strategy.py:401–419`，`README.md:37,48–49`）。
2. **中｜回溯数据与现金时点。** 缓存仅保存下载时点，无法逐笔核对公司行动的原始公告和数据修订。统一在除息后 21 个交易日开盘入账，可能早于或晚于实际支付日，影响可用现金和后续成交量。整日行情缺失可能影响月界及滞后计算。若源数据缺少某只基金的资本利得字段，程序会按零处理。正式缓存的五只基金均有该字段，且全期值为零（`strategy.py:80–97,121–144,219–224,272–293`，`config.yaml:22`，`README.md:51–52`）。
3. **低｜文档中的部分检查缺少运行记录。** README 记载扰动成交日收盘及分配、按资产缩放价格及分配的检查。交付脚本及官方日志可追溯的检查为信号与成交日期约束和样本内前缀逐日一致性校验，未包含上述两项扰动检查的代码或结果（`README.md:34–37`，`strategy.py:401–414,434–435`，`codex_rerun_logs/rerun_20261128_061621.log:11–12`）。
4. **低｜记录标识与路径。** 结果文件登记原策略目录下的命令及日志路径，编排器给出的复跑命令在审查副本运行。两份可读日志副本的内容及登记摘要一致。结果文件预告的审查文件名与本次指定交付名不同。配置中的策略标识在 `924_` 后有空格，原样写入日志 JSON，与目录名不同（`backtest_results.md:1,4–8`，`config.yaml:1`，`strategy.py:423–424`，`codex_rerun_logs/rerun_20261128_061621.log:20`）。

论文对照方面，README 将论文式 (2.4) 和 (5.2) 的概率密度二次惩罚落实为有限情景的截断二次效用，再用 SLSQP 求多情景的共同效用下界。风险厌恶按收益单位换算与说明一致。论文的连续时间控制、BSDE、最优控制等价定理与再保险属于原论文内容，README 已披露离散改编范围（`README.md:9–15,53`，`strategy.py:151–166,169–206`）。[原论文](https://arxiv.org/html/2408.08595v1)

## 数据与滞后

- 唯一行情来源是通过 yfinance 获取的 Yahoo Finance 免费公开日线及公司行动数据。官方日志的 `DATA_FETCHED_AT` 与本地 CSV 首行一致。读取路径只使用 `Open`、`Close`、`Dividends` 和 `Capital Gains`，其中价格沿用拆股归一口径。缓存中 BIL 的反向拆股前后开收盘价连续。代码无 CRSP、WRDS、PERMNO、加密货币抓取、付费接口、券商接口或真实下单路径（`config.yaml:2–3`，`strategy.py:34–38,48–107,121–148,387–392`，`data_cache/yahoo_75ac5ea4bac3424c.csv:1–5`）。[yfinance 项目说明](https://github.com/ranaroussi/yfinance) · [Yahoo Finance 历史数据说明](https://help.yahoo.com/kb/finance/historical-prices-adjusted-close-sln2311.html)
- 配置和 README 均披露每次买入或卖出按名义金额分别扣 2 bp 成本、5 bp 滑点。代码在开盘资金约束中预留这两项开支并扣除，等权基准沿用同一执行口径。开盘同价成交、零碎份额、即时使用卖出资金及固定滑点是模拟假设，README 已说明开盘排队、市场冲击、容量和实际交收的局限（`config.yaml:18–22`，`strategy.py:242–265,272–286,416–419`，`README.md:26–28,48,51`）。
- 样本内为 2009-01-02 至 2018-12-31，样本外为 2019-01-02 至 2025-12-31。敏感性只接收截断至样本内最后一日的行情。正式运行使用同一配置和连续持仓、现金及应收状态，并逐日比对全样本的样本内前缀和截断运行。官方日志所列区间与说明一致（`strategy.py:117–118,321–325,401–419`，`README.md:26,32,37`，`codex_rerun_logs/rerun_20261128_061621.log:20`）。

## 第二遍：滞后与幸存者偏差

- **时序与标签。** 单独重读了行情到成交的路径。月末信号切片只到当日收盘，滚动复合收益只回看历史，未见未来收益标签或全样本拟合。默认隔一交易日开盘成交，未见同日收盘成交或成交日收盘参与当日定量。缺失和无效开收盘价报错，未见报价前填或后填。月界和滞后按实际数据行推断，未接独立的交易所日历。用常规美股节假日及已知临时休市筛查缓存，未发现额外的缺日（`config.yaml:19`，`strategy.py:121–166,219–238,279–295,409–414`）。[纽约证券交易所假日规则](https://www.nyse.com/trade/hours-calendars) · [临时休市公告](https://ir.theice.com/press/news-details/2024/The-New-York-Stock-Exchange-Will-Close-Markets-on-January-9-to-Honor-the-Passing-of-Former-President-Jimmy-Carter-on-National-Day-of-Mourning/default.aspx)
- **发布与到账。** 代码没有宏观数据、财报或成分公告输入。除息记录按其日期进入收盘信号，成交日的分配只在当日开盘之后登记，旧应收款达到设定滞后后才进入开盘可用现金。未见代码直接提前读取之后日期的发布值。回溯快照缺少公告及修订时间，无法从中还原当时可见的分配数据（`strategy.py:56–70,83–97,134–148,279–295`，`README.md:35,52`）。
- **幸存者偏差。** 五只基金在预热开始前均已成立，缓存中每只都从预热首日覆盖至样本末日。未见成立前的代理价回填或使用事后指数成员重建持仓。固定池没有按历史时点执行的准入、退出或替换规则，跨样本存续的事后名单排除了退出者；现有结果仅代表这组事后指定的基金（`config.yaml:2–7`，`strategy.py:121–144,388–392`，`README.md:48`）。[SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy) · [TLT](https://www.ishares.com/us/products/239454/ISHARES-20-YEAR-TREASURY-BOND-ETF) · [GLD](https://www.spdrgoldshares.com/usa/gld/) · [DBC](https://www.invesco.com/us/en/financial-products/etfs/invesco-db-commodity-index-tracking-fund.html) · [BIL](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** `simulate` 将成交日的 `opens[row]`、原份额、开盘可用现金及滞后得到的目标权重传入 `execute_at_open`（`strategy.py:279–287`）。旧仓用开盘价估值，二分法根据该估值及成本和滑点确定可投资金额，用该金额乘目标权重得到新仓名义金额，再除以同一开盘价得新份额。买卖名义金额是开盘时新旧仓位名义金额的绝对差（`strategy.py:242–265`）。成交日收盘价首次用于该日收盘净值，日换手的分母为上一交易日收盘净值（`strategy.py:289–295`）。成交股数、交易名义金额和资金余量均未使用成交日收盘价或更晚的价格。

## 参数敏感性

- 主要参数是 252 日回看、21 日收益期、两个 63 日压力窗口、风险厌恶 θ=10、漂移半径 0.50、风险资产单只调仓目标上限 55%（BIL 为 100%）及协方差压力开关。执行采用月度调仓、1 个交易日成交滞后、21 个交易日分配现金滞后及 2 bp 成本和 5 bp 滑点（`config.yaml:9–27`，`strategy.py:151–166,219–238`）。
- 复用官方日志的 7 组样本内结果，含默认值。默认样本内 CAGR 约 5.65%，BIL 超额夏普约 0.659。θ=8、12 时分别为 5.47%／0.625 和 5.76%／0.687。漂移半径 0.25、0.75 时分别为 5.82%／0.659 和 5.46%／0.678，半径 0.75 时年化双边换手约从 3.27 倍升至 3.69 倍。成本和滑点翻倍后为 5.41%／0.632。单分布和点估计漂移同时替换后为 4.72%／0.509，无法归因于某一单项（`codex_rerun_logs/rerun_20261128_061621.log:3–10,19`，`strategy.py:352–384`）。
- 在已测试的局部范围内，风险厌恶和漂移半径变化未使样本内表现陡降，换手和成本有可见影响。21 日收益重叠，漂移标准误依赖近似独立窗口数，短压力窗口对历史情景取样敏感。日志未覆盖窗口长度、权重上限、调仓频率、执行滞后及参数交互。该范围不足以判断跨资产池或跨市场阶段的稳定性（`strategy.py:151–166,352–384`，`README.md:50`）。本会话未追加探针、调参或重新评估样本外。

## 建议

1. 保留官方基线和本次结论，将样本外结果与事后固定池、回顾性切分、开盘成交假设一并披露。后续若要评估选池偏差，先冻结按时点可执行的入选与退出规则，保留退市历史，再用未用于选择的区间评估。
2. 将交易所会话、公司行动公告及实际支付日纳入数据检查，逐次保留输入快照。留存 README 两项扰动检查的可复核记录，统一运行路径、审查文件名和策略标识。

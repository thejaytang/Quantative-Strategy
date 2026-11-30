# REVIEW（Codex 自审）— 928_portfolio_optimization_rules_beyond_the

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话未编写这份策略副本。
- 审查时间：2026-11-28 08:08:19 CET（Europe/Oslo）
- 结论：PASS
- 复跑：`cd /workspace/codex_runs/quant_burn/review_runs/928_portfolio_optimization_rules_beyond_the_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`。编排器记录开始时间为 2026-11-28 06:26:25 CET（Europe/Oslo），耗时 3 秒，退出码 0。日志为 `/workspace/codex_runs/quant_burn/review_runs/928_portfolio_optimization_rules_beyond_the_self/codex_rerun_logs/rerun_20261128_062653.log`，本会话计算的 SHA-256 为 `1511d68ff3053917318f6d8df86615d02ea1650c4234946c63e1010f8ecbd405`，与 `backtest_results.md:8` 一致。日志全文与 `backtest_results.md:15–30` 逐字一致。此次沿用该官方复跑日志，未再次运行策略。

## 数字核对

`backtest_results.md:9` 的全样本成交数与日志一致。策略样本内 564 笔、样本外 567 笔，合计 1131 笔。每笔是单只 ETF 的一次非零模拟买卖（`strategy.py:237–257`、`strategy.py:334–335`）。策略和基准的两段成交数及累计收益，分别经相加和复合后与全样本一致。`RESULTS_JSON` 中的策略三段及基准全样本字段也与对应的逐段输出一致。`backtest_results.md:5–7` 保留原目录的运行记录，审查副本内的 `logs/run_20261128_062625.log` 与指定日志内容相同。

```text
Strategy IS: {"cagr": 0.08004161806780052, "ann_vol": 0.17707910697110524, "sharpe": 0.5234735146097174, "sharpe_excess": 0.5168485218989081, "max_drawdown": -0.4314438074594177, "total_return": 0.9241732461261509, "turnover": 3.737185852802282, "n_trades": 564}
Strategy OOS: {"cagr": 0.11255399036151537, "ann_vol": 0.17670623214164816, "sharpe": 0.6922824703861615, "sharpe_excess": 0.5656539760177268, "max_drawdown": -0.3081107130873528, "total_return": 1.604875544383118, "turnover": 5.345390113071284, "n_trades": 567}
Strategy FULL: {"cagr": 0.09662029324827093, "ann_vol": 0.1768700587218578, "sharpe": 0.6101494168357652, "sharpe_excess": 0.5418724222255201, "max_drawdown": -0.4314438074594177, "total_return": 4.01223183199025, "turnover": 4.563198122722465, "n_trades": 1131}
Equal-weight benchmark IS: {"cagr": 0.08960662619619608, "ann_vol": 0.20552057983286134, "sharpe": 0.5205230432589218, "sharpe_excess": 0.5150144325334644, "max_drawdown": -0.4725174380861228, "total_return": 1.0739235966749288, "turnover": 0.39599923221369737, "n_trades": 918}
Equal-weight benchmark OOS: {"cagr": 0.12436347085346533, "ann_vol": 0.17466402919646534, "sharpe": 0.7589675835282121, "sharpe_excess": 0.6308593238349741, "max_drawdown": -0.3662859595441378, "total_return": 1.8638382310363846, "turnover": 0.3127365320760783, "n_trades": 972}
Equal-weight benchmark FULL: {"cagr": 0.10732223759792503, "ann_vol": 0.1902778030502553, "sharpe": 0.6312867291158766, "sharpe_excess": 0.5677432962467656, "max_drawdown": -0.4725174380861228, "total_return": 4.939381684406234, "turnover": 0.35323351293320365, "n_trades": 1890}
PARAM_COMBOS_TRIED: 6
```

## 主要问题

1. **严重度 中，固定资产池的幸存者偏差**（`config.yaml:2`、`strategy.py:397–402`、`README.md:55`）。资产池是事后固定的九只连续存续、历史完整的行业 ETF。代码没有随上市、停牌或退市调整资格和处理退出的规则。结果的适用范围限于这组原始基金。
2. **严重度 中，样本外只是一段回溯留出**（`config.yaml:5–7`、`strategy.py:339–345`、`strategy.py:348–370`、`strategy.py:406–410`、`README.md:50–56`）。变体只计算到样本内截止日。正式路径从 2008-07-01 连续运行到 2025-12-31，再按 2016-12-30 切分指标，样本外从 2017-01-03 起延续持仓和滚动历史。代码未发现用样本外指标选参的路径。缺少事前冻结记录，无法判断研究阶段的选型是否受样本外历史影响。样本外策略的最大回撤幅度小于等权基准，但 CAGR、夏普和超额夏普均低于基准，年化换手更高（指定日志第 10、13 行）。
3. **严重度 中，开盘撮合与公司行动的近似**（`strategy.py:128–136`、`strategy.py:237–254`、`strategy.py:283–297`、`README.md:58–59`）。撮合允许分数份额、同步完成买卖和即时复用卖出资金，固定滑点未反映开盘流动性或市场冲击。2016 年 XLF 向持有人实物分派 XLRE。副本快照把该事件列作拆分，代码沿用调整后报价，未单列 XLRE 持仓及其处置，无法从日志量化影响。[SEC 基金公告](https://www.sec.gov/Archives/edgar/data/1064641/000119312516719418/R2.htm)
4. **严重度 低，全体标的同日缺行无法识别**（`strategy.py:110–126`、`strategy.py:260–269`、`strategy.py:301–309`、`README.md:59`）。代码检查已有行的开收盘价，并以行情行当作交易日历。如果整日被供应商漏掉，下一个观测行可能被当作次日，月首触发和分派入账也可能移动。本次核对了快照起止日、行日期顺序及报价字段，未逐日与交易所日历对照。

## 数据与滞后

- 唯一行情来源为 Yahoo Finance 的免费公开日线和公司行动，代码先读本地 CSV，缺失时才调用 `yfinance.download`。快照的抓取时间与日志一致。代码和配置没有 CRSP、WRDS、PERMNO、加密资产抓取、付费数据接口、券商接口或实际下单路径（`strategy.py:44–96`、`strategy.py:397–412`、`config.yaml:2–3`）。[yfinance 项目说明](https://github.com/ranaroussi/yfinance)
- 信号使用拆分调整后的收盘价及当日除息分派，执行使用拆分调整后的开盘价。代码未读取 `Adj Close`。分派按前一收盘持仓确认，在除息后第 30 个观测交易日才计入可用现金。BIL 日总收益仅用于事后计算超额夏普（`strategy.py:56–68`、`strategy.py:119–143`、`strategy.py:283–299`、`strategy.py:316–331`、`config.yaml:12`）。[yfinance 价格调整说明](https://ranaroussi.github.io/yfinance/advanced/price_adjustment.html)
- 佣金和滑点各为单边成交名义额的 5 个基点。合计 10 个基点从卖出所得扣除并加到买入支出，资金不足时同比缩减买入。等权基准使用同一规则，与 README 披露一致（`config.yaml:10–11`、`strategy.py:244–257`、`strategy.py:280`、`strategy.py:406–410`、`README.md:31–36`）。
- 目标函数与论文第 6.3 节式 (54) 及 `README.md:11–18` 的符号、最大权重惩罚和纯多头预算约束一致。代码用九只 ETF 的日收益做滚动矩估计和协方差收缩，论文的实证分布拟合使用股票指数和多频 MCMC。README 已披露这属于回测改编（`strategy.py:147–215`、`README.md:9`、`README.md:57`）。[Markov 与 Markov 原论文](https://arxiv.org/pdf/2305.08530)

## 第二遍：滞后与幸存者偏差

- **信号与成交。** 单独从行情输入追到成交：日收益分母用前一行收盘，信号窗口明确止于当日，未使用未来收益标签。月首在收盘后把权重放到 `row + lag`，默认滞后一行，入口禁止零滞后。执行先取排定权重和当日开盘价，然后才用当日收盘估值，再计算下一笔信号。未发现信号日收盘成交或使用未来月份日期触发（`strategy.py:135–143`、`strategy.py:291–309`、`strategy.py:381–384`、`config.yaml:8–9`）。
- **缺值与发布日期。** 开收盘缺值报错，未见前填、后填或插值。补零仅用于缺省的资本利得分派字段。输入不含需按公布时间滞后的财报或宏观数据。现金分派固定滞后模拟入款，实际付款日和供应商首次公布时间无逐笔记录，无法排除历史修订或个别入账时差。当天尚未入账的应收分派不进入当天开盘资金（`strategy.py:120–136`、`strategy.py:283–295`、`README.md:48`、`README.md:58–59`）。
- **上市、退市与指数成分。** 九只基金是 1998-12-16 成立的原始系列，BIL 于 2007-05-25 上市，均早于预热开始。固定仅纳入原始系列的规则当时可以定义。XLRE 和 XLC 后续成立，代码未动态纳入，也没有退市处置。模型直接读 ETF 当期报价，未用今天的指数成分重建历史。资产池仍是事后选定，且全段要求每个标的都有报价，无法据此消除幸存者偏差（`config.yaml:2–7`、`strategy.py:119–126`、`strategy.py:397–402`、`README.md:55`）。[原始九只及后续基金成立日期](https://www.sectorspdrs.com/api/documents/by-fullname/General%20Documents/2025%20Investing%20With%20Sector%20SPDRs) [BIL 发行方资料](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**PASS。** 成交函数收到的 `prices` 是成交日 `market.opens[row]`，用开盘价标记旧持仓，以开盘可用组合价值乘已排定权重，求出买卖名义额。买入按扣除成本后的可用资金缩放，再用同一开盘价折算成交后的份额。现金只含已有现金及当日已到设定期限的历史分派。当日收盘价或更晚价格均不参与份额、名义额或剩余持仓的求解（`strategy.py:237–257`、`strategy.py:283–309`）。同一开盘价兼作定量与模拟撮合价是本文采用的成交假设（`README.md:58`）。

## 参数敏感性

- 主参数为 252 个交易日的回看期、风险厌恶 5.0、均值不确定性乘数 1.0、协方差对角收缩 0.10、偏度马氏距离平方上限 0.95。执行参数为月首信号、滞后 1 个交易日、佣金和滑点各 5 个基点、现金分派入账滞后 30 个交易日（`config.yaml:8–23`、`strategy.py:157–195`）。
- 指定日志第 4–9 行显示，样本内默认 CAGR 为 8.00%，超额夏普为 0.517。风险厌恶改为 3、7，CAGR 分别为 8.47%、7.75%。不确定性乘数改为 0.75、1.25，CAGR 分别为 7.39%、8.47%，对应年化换手为 4.40 倍、3.24 倍，说明均值惩罚会影响换手和回报。佣金和滑点各升至 15 个基点时，CAGR 降至 7.20%，超额夏普降至 0.475，低于默认成本下等权基准样本内的 0.515。压力情景未同时测试基准，无法由此得出同成本压力下的相对结果。
- 日志共计六组，含默认方案。其余五组仅作样本内变动（`strategy.py:348–371`、`strategy.py:417`）。回看期、收缩、偏度上限、成交滞后及参数交互均未在日志中覆盖。样本内交易成本与不确定性乘数的变化已足以改变对绩效的解读，现有证据不足以断言参数稳健。此次沿用日志，未加做探针或调整参数。

## 建议

- 保留开盘定量规则，并用小型回归检查锁住该行为。仅扰动成交日收盘价时，该日成交名义额和份额应保持一致。
- 若研究要扩展到动态行业池，事先固定资格、历史成分可得时点及退市处置规则，并用交易所日历检查整日缺报。按发行方公告核对分派入账日和 XLF 实物分派处理。
- 后续若需评估参数稳健性，先在样本内预先定义回看和收缩的少量情景，并对策略与基准同时施加相同成本压力。保留预设配置及留出区间供之后评估。

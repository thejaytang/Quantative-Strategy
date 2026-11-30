# REVIEW（Codex 自审）— 592_conformal_kelly_when_marginal_coverage_t

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。本会话在审查副本上工作，策略由另一会话编写。
- 审查时间：2026-11-27 18:39:16 CET（Europe/Oslo）
- 结论：PASS
- 复跑：编排器在 2026-11-27 18:28:39 CET（Europe/Oslo）执行 `cd /workspace/codex_runs/quant_burn/review_runs/592_conformal_kelly_when_marginal_coverage_t_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，耗时 53 秒，退出码 0。本会话复用该官方复跑。日志为 `/workspace/codex_runs/quant_burn/review_runs/592_conformal_kelly_when_marginal_coverage_t_self/codex_rerun_logs/rerun_20261127_182936.log`，实算 SHA-256 为 `d10e7bbaebe13d1cbb2c700cf17d6e33910d76ccd980d7707fb140268e4e318d`，与 `backtest_results.md:8` 一致。报告第 5、7 行列出原目录的命令和日志路径。审查副本内的两份日志以及报告所嵌日志正文逐字节相同。

## 数字核对

```text
ROBUSTNESS (IS ONLY, through 2021-12-31):
ROBUSTNESS_calibration_400: {"cagr": 0.16866808209941064, "ann_vol": 0.15141483250071505, "sharpe": 1.105926715497376, "sharpe_excess": 1.052381416572176, "max_drawdown": -0.2914390224063417, "total_return": 1.5461177374177892, "turnover": 5.852231126451587, "n_trades": 10462}
ROBUSTNESS_calibration_600: {"cagr": 0.16527432742716486, "ann_vol": 0.15248250466114305, "sharpe": 1.0801666800995697, "sharpe_excess": 1.027006095735175, "max_drawdown": -0.2916497055689128, "total_return": 1.5021046320511697, "turnover": 5.850674604640543, "n_trades": 10462}
ROBUSTNESS_residual_standard_deviation: {"cagr": 0.15897010826786762, "ann_vol": 0.14815608908970507, "sharpe": 1.0706721059070339, "sharpe_excess": 1.0159405364948815, "max_drawdown": -0.2920125177531674, "total_return": 1.4220279734531127, "turnover": 5.834397387737367, "n_trades": 10462}
ROBUSTNESS_higher_friction: {"cagr": 0.15639017515598663, "ann_vol": 0.1520076305705789, "sharpe": 1.032696859232602, "sharpe_excess": 0.9793856781841358, "max_drawdown": -0.2923304889890548, "total_return": 1.3898791749312753, "turnover": 5.881691838676477, "n_trades": 10462}
LOOKAHEAD_SELF_CHECK: IS prefix matches; matured labels only; lagged signals and split-adjusted open sizing
IS: {"cagr": 0.16663827155176736, "ann_vol": 0.15200010109090237, "sharpe": 1.0908178406319606, "sharpe_excess": 1.0374845375744248, "max_drawdown": -0.2918184223007273, "total_return": 1.5197165945106867, "turnover": 5.882142397648957, "n_trades": 10462}
OOS: {"cagr": 0.10468372141847193, "ann_vol": 0.15114650775465457, "sharpe": 0.7342675227962815, "sharpe_excess": 0.4894759625377214, "max_drawdown": -0.19350930739372374, "total_return": 0.30975052893324406, "turnover": 5.918344050949618, "n_trades": 4901}
FULL: {"cagr": 0.14698797606292624, "ann_vol": 0.15170886810775872, "sharpe": 0.9804172969426086, "sharpe_excess": 0.8676908805538387, "max_drawdown": -0.2918184223007273, "total_return": 2.300200142422259, "turnover": 5.8934121010237766, "n_trades": 15363}
BENCHMARK: {"name": "Daily equal weight, same ETF universe", "is": {"cagr": 0.12398893123674837, "ann_vol": 0.1560639205259719, "sharpe": 0.8280101722183899, "sharpe_excess": 0.7760713557247606, "max_drawdown": -0.327497029302354, "total_return": 1.0154441593773127, "turnover": 1.9360919541743167, "n_trades": 12088}, "oos": {"cagr": 0.10160427881829115, "ann_vol": 0.1487861898920869, "sharpe": 0.7247803369953767, "sharpe_excess": 0.4758818695023944, "max_drawdown": -0.1886424861911139, "total_return": 0.2998784855316241, "turnover": 1.925997870892336, "n_trades": 5464}, "full": {"cagr": 0.11697217816561967, "ann_vol": 0.15380267783550194, "sharpe": 0.7968991430477127, "sharpe_excess": 0.6856303365273865, "max_drawdown": -0.327497029302354, "total_return": 1.6198325015649457, "turnover": 1.9329496301626519, "n_trades": 17552}}
INTERVAL_COVERAGE: {"nominal": 0.75, "is": {"coverage": 0.7493288590604027, "observations": 11920}, "oos": {"coverage": 0.752643504531722, "observations": 5296}, "by_year": {"2016": {"coverage": 0.7332251082251082, "observations": 1848}, "2017": {"coverage": 0.9233695652173913, "observations": 1840}, "2018": {"coverage": 0.7364130434782609, "observations": 1840}, "2019": {"coverage": 0.770021645021645, "observations": 1848}, "2020": {"coverage": 0.5420258620689655, "observations": 1856}, "2021": {"coverage": 0.814935064935065, "observations": 1848}, "2022": {"coverage": 0.5782608695652174, "observations": 1840}, "2023": {"coverage": 0.8198689956331878, "observations": 1832}, "2024": {"coverage": 0.8711180124223602, "observations": 1288}}}
PARAM_COMBOS_TRIED: 5
```

`backtest_results.md:15` 起的整个日志块与官方复跑输出一致。逐项解析确认 `RESULTS_JSON` 中的 IS、OOS、FULL 和基准指标与各自单列行一致。IS 有 10462 笔、OOS 有 4901 笔，合计 15363 笔，与报告第 9 行相同。`strategy.py:199`、`strategy.py:212` 按开盘名义金额变动逐标的计数，`strategy.py:318` 对两个区间分别要求非零成交，表明回测中确有模拟调仓。计数单位是单个 ETF 的一次调仓。

## 主要问题

1. **中｜事后固定资产池与历史 OOS。** 八只 ETF 按论文事后公布的名单固定，均存续至样本末。代码要求各标的历史完整，缺价时报错，缺乏当时可重建的入池规则及退市、清算处理。OOS 是论文已披露历史中的时间切片，且论文的 Config A 经样本内搜索选出。结果应限定于该名单及历史区间。见 `config.yaml:2`、`strategy.py:64`、`strategy.py:273`、`README.md:32`、`README.md:36`。[论文 §4、§10](https://arxiv.org/html/2608.01494v3#S4)
2. **中｜除息金额可用时点与开盘资金假设。** 用事后快照中的除息日金额在当日开盘给已有持仓计入分配并假定即时再投资。代码没有逐笔公告时戳，也未区分除息日和实际到账日。开盘即有该金额、可用同一开盘价再平衡及买卖净额结算，均是模拟假设。README 有说明。未发现从未来报价取值的路径，历史分配的开盘可用性仍依赖数据。见 `strategy.py:50`、`strategy.py:74`、`strategy.py:195`、`strategy.py:205`、`README.md:23`、`README.md:36`。
3. **低｜日期缺口校验弱于文档。** README 称有明确日期缺口就停止。代码只查日期排序、唯一性、首尾覆盖和已有行的价格字段，未用交易日历检查所有标的共同缺失的整行。若整日缺失，行偏移仍会继续，标签和换手年化会按剩余日期计算。本次静态核对确认缓存日期有序、唯一，现存行必需的价格和分配字段有效。见 `README.md:21`、`strategy.py:58`、`strategy.py:69`、`strategy.py:85`、`strategy.py:184`、`strategy.py:231`。
4. **低｜README 对交割用语可更精确。** “开盘实际变动名义金额”在代码里是分数单位的模拟再平衡金额，费用和滑点都按固定费率扣现金，滑点未单独改写成交价。开盘流动性、部分成交及市场冲击未建模。见 `README.md:24`、`README.md:36`、`strategy.py:190`、`strategy.py:198`、`strategy.py:209`。

## 数据与滞后

- 唯一市场数据入口为无需付费凭证的公开 Yahoo Finance 日线及分配数据，经 `yfinance` 下载或读本地 CSV。八个标的的开、收盘价采用拆分调整口径，BIL 用复权收盘；BIL 仅用于事后超额夏普，现金在回测中按零息处理。代码没有 CRSP、WRDS、PERMNO、加密货币取数、付费 API、券商接口或真实下单路径。缓存首行时间与官方日志的 `DATA_FETCHED_AT` 一致。见 `config.yaml:2`、`strategy.py:33`、`strategy.py:54`、`strategy.py:95`、`strategy.py:192`、`strategy.py:218`。[yfinance 数据来源](https://ranaroussi.github.io/yfinance/)、[价格调整文档](https://ranaroussi.github.io/yfinance/advanced/price_adjustment.html)
- 主配置单边交易成本 3 bps、滑点 2 bps，合计按买卖变动的绝对名义金额扣除。求解扣费后净值时已计入费用。等权基准走同一模拟器和费率。见 `config.yaml:30`、`strategy.py:190`、`strategy.py:198`、`strategy.py:321`、`README.md:24`。
- IS 为 2016–2021，OOS 为 2022 年起至 2024-09-20。预测和持仓跨界连续，参数固定，模型按当时已到期标签重新拟合。四个敏感性变体只取到 IS 截止日。主配置全样本与截断 IS 的目标、点预测和区间半宽按日期比对，相等后才进入正式模拟。见 `config.yaml:4`、`strategy.py:137`、`strategy.py:236`、`strategy.py:298`、`strategy.py:308`。
- 与论文和 README 对照，期限集成、成熟残差分位数和收缩定仓符合所述思路。这份实现使用新抓取行情、纯多头加现金、总目标上限 100%、开盘执行及 CAGR 评分，论文使用冻结快照、允许做空和更高总杠杆，以年化净对数增长评分。README 披露了主要实现差异和略去的 Config B。论文附录的作者复现包需向作者索取，本次比对依据公开正文。见 `README.md:7`、`README.md:11`、`README.md:21`、`strategy.py:174`、`strategy.py:225`。[论文 §3–4](https://arxiv.org/html/2608.01494v3#S3)、[附录 A](https://arxiv.org/html/2608.01494v3#A1)

## 第二遍：滞后与幸存者偏差

- **信号与标签。** 收盘特征在该收盘后可用。`fit_stop = as_of - horizon + 1` 是切片的排他上界，最后用于训练的标签终点是重拟合日收盘。期限组合和区间校准均在相应 21 日结果到期后录入残差，扩展锚只沿时间延用最近一次已计算的值。目标权重用 `shift(lag_sessions)` 推迟，默认且最少一个交易日，随后在开盘成交。未发现同收盘成交、未来标签进入信号或报价前填。`strategy.py:69`、`strategy.py:122`、`strategy.py:135`、`strategy.py:139`、`strategy.py:154`、`strategy.py:161`、`strategy.py:166`、`strategy.py:184`、`strategy.py:259`。
- **行情和发布时点。** 开盘单位价只取前日总回报收盘标记、前日收盘价、当日开盘价和当日分配额。拆分对同口径价格或分配金额的统一比例调整在比率中抵消。收盘行情、BIL 当日收盘以及未来结果分别用于日终估值或事后统计。无财报、宏观发布或指数成员字段进入信号。第二遍确认分配金额仍依赖开盘前已知的假设，报价快照也缺少逐日历史修订记录。`strategy.py:45`、`strategy.py:74`、`strategy.py:211`、`strategy.py:218`、`strategy.py:328`。
- **上市与历史资产池。** 逐只查阅基金资料，八只标的均在预热起点前成立或已上市，缓存从预热首日就有这八只的报价。BIL 晚于预热起点上市，其早期空值不参与信号或同期绩效。策略直接使用基金自身报价，无指数成分回填。事后固定存续名单仍带来选择及幸存者偏差，代码无历史进出池、退市和清算分支。`config.yaml:2`、`config.yaml:5`、`strategy.py:64`、`strategy.py:85`、`strategy.py:273`、`README.md:36`。[SPY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy)、[QQQ](https://www.invesco.com/us/en/financial-products/etfs/invesco-qqq-trust-series-1.html)、[DIA](https://www.ssga.com/us/en/institutional/etfs/state-street-spdr-dow-jones-industrial-average-etf-trust-dia)、[MDY](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-midcap-400-etf-trust-mdy)、[GLD](https://www.ssga.com/us/en/individual/etfs/spdr-gold-shares-gld)、[SLV](https://www.sec.gov/Archives/edgar/data/1330568/000143774926006059/slv20251231_10k.htm)、[USO](https://www.sec.gov/Archives/edgar/data/1327068/000141057824000108/uso-20231231x10k.htm)、[DBC](https://www.invesco.com/us/en/financial-products/etfs/invesco-db-commodity-index-tracking-fund.html)、[BIL](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)

## 成交数量检查

**通过。** 逐步追踪实际模拟买卖金额及目标单位数。执行日开盘单位价是前收盘总回报标记乘 `(当日开盘价 + 当日分配额) / 前收盘价`（`strategy.py:76`、`strategy.py:81`）。用它乘以旧持仓，再加现金得开盘净值。以滞后权重和该开盘净值求解扣费后的净值，目标名义额等于权重乘扣费后净值，交易名义额取目标额与开盘旧持仓额之差的绝对值，目标单位数为目标额除以开盘单位价（`strategy.py:184`、`strategy.py:195`、`strategy.py:198`、`strategy.py:202`、`strategy.py:209`）。当天收盘价及上一日组合收盘净值都只进入收益记账（`strategy.py:211`、`strategy.py:213`），因此从目标到数量、费用和剩余现金的求解均未使用成交日收盘或更晚的价格。

## 参数敏感性

- **主要参数。** 特征为 21、63、252 日动量和 20 日指数加权波动率；岭惩罚 10、至少 750 条有效训练标签、每 21 日重拟合。期限 12、16、21、27、34 日统一到 21 日。校准窗口 500 日、名义覆盖率 75%、扩展锚权重 0.30、每 21 日刷新，固定尺度除数 1.2816。定仓使用 0.15 分数凯利、单只上限 75%、总仓位上限 100%、五日等权平滑，执行滞后一场。见 `config.yaml:10`、`config.yaml:18`、`strategy.py:149`。
- **官方 IS 对照。** 日志记载五个配置，包括主配置。主配置 IS CAGR 为 16.66%，400 日和 600 日校准窗分别为 16.87% 和 16.53%，两侧单点变化较小。改用滚动残差标准差后为 15.90%，单边总摩擦升至 20 bps 后为 15.64%，说明收益对风险尺度和摩擦设定有依赖。日志未报告按同一总敞口匹配的对照，风险尺度的收益差异可能同时包含敞口变化。见 `codex_rerun_logs/rerun_20261127_182936.log:3`、`strategy.py:170`、`strategy.py:302`。
- **脆弱性判断。** 未见对分数凯利、上限、锚权重、期限集成及平滑天数的替代结果。按公式，区间半宽以平方倒数进入定仓，尺度除数与凯利分数共同决定截断前权重。单只上限可改变相对权重，总上限约束生效时会压平整组权重的同比变化。日志未报告触顶次数，无法判断效果有多少来自模型信号、横截面配置或总敞口。OOS 主策略 CAGR 为 10.47%，同池等权为 10.16%，超额夏普分别约 0.489 和 0.476，主策略最大回撤更大且年化双边换手约 5.92 倍，对照约 1.93 倍。OOS 边际优势易受摩擦及样本变化影响。总体 OOS 覆盖约 75.26%，2022 年只有约 57.83%。覆盖统计要求预测起点和到期都在各自区间，整体匹配不足以支持逐年稳定或收益优势。见 `strategy.py:170`、`strategy.py:244`、`strategy.py:328`、`codex_rerun_logs/rerun_20261127_182936.log:10`、`codex_rerun_logs/rerun_20261127_182936.log:12`、`codex_rerun_logs/rerun_20261127_182936.log:13`。本次敏感性判断只使用官方日志及代码，未另跑探针或改选参数。

## 建议

1. 补交易日历的整日缺口检查，并保存分配事件的公告时戳与支付日，以便复核开盘可用金额。
2. 若要判断该方法能否推广到固定名单之外，预先写明可按历史时点重建的入池及退市处理规则，并保留锁定配置后的新时间段作评估。
3. 下次样本内稳健性分析优先记录总上限触顶比例、总敞口和费前费后差异，并用敞口匹配的对照检验区间尺度的贡献。

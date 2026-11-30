# REVIEW（Codex 自审）— 936_optimal_covariance_cleaning_for_heavy_ta

- 审查人：Codex（codex exec, model_reasoning_effort=xhigh, channel=codex-cli）自审
- 说明：此次入库前审查为作者（Codex）自审，不是独立第三方审查。审查在单独会话进行，本会话未编写此策略副本。
- 审查时间：2026-11-28 13:35:59 CET（Europe/Oslo）
- 结论：PASS
- 复跑：复用任务指定的编排器官方日志。编排器提供的副本运行命令为 `cd /workspace/codex_runs/quant_burn/review_runs/936_optimal_covariance_cleaning_for_heavy_ta_self && /workspace/investment-system/strategies/.venv/bin/python strategy.py`，开始于 2026-11-28 13:11:53 CET（Europe/Oslo），退出码 0，耗时 15 秒。日志为 `/workspace/codex_runs/quant_burn/review_runs/936_optimal_covariance_cleaning_for_heavy_ta_self/codex_rerun_logs/rerun_20261128_133152.log`，实算 SHA-256 为 `11a3abe3a5f9dd1b1b9c57301607e025581fd6d3966ff6e62f174bedeaea6ae8`，与 `backtest_results.md:8` 一致，日志正文也逐字一致。回测记录的运行目录、日志路径及日志首行的警告指向原目录（`backtest_results.md:5–8`、`backtest_results.md:15`），审查按指定哈希确认日志内容，开始时间、退出码和耗时采用编排器元数据。本会话未另行复跑。

## 数字核对

```text
OFFICIAL_PARAMETERS: {"estimator": "student_t_mp", "lookback_sessions": 252, "degrees_of_freedom": 6.0, "commission_bps": 2.0, "slippage_bps": 5.0}
STRATEGY IS: {"cagr": 0.10662911602758118, "ann_vol": 0.14779935861424084, "sharpe": 0.7598602988403069, "sharpe_excess": 0.7069402330658776, "max_drawdown": -0.32706002512993826, "total_return": 1.8928340851078067, "turnover": 1.915575536524474, "n_trades": 1357}
BENCHMARK IS: {"cagr": 0.11930635092226183, "ann_vol": 0.19217915206928585, "sharpe": 0.683259352076984, "sharpe_excess": 0.6426084696998237, "max_drawdown": -0.39185300551413127, "total_return": 2.2597717797046926, "turnover": 0.48921214692571624, "n_trades": 4032}
STRATEGY OOS: {"cagr": 0.10198959700717469, "ann_vol": 0.1189938483373736, "sharpe": 0.8758493680447932, "sharpe_excess": 0.479660785941855, "max_drawdown": -0.14018289683216545, "total_return": 0.2738227318205595, "turnover": 1.698664288431697, "n_trades": 328}
BENCHMARK OOS: {"cagr": 0.1573195071962099, "ann_vol": 0.16221725979633062, "sharpe": 0.9817712584891232, "sharpe_excess": 0.6908496750827693, "max_drawdown": -0.20770527984925913, "total_return": 0.43922795563735684, "turnover": 0.40054758530451795, "n_trades": 960}
STRATEGY FULL: {"cagr": 0.10573658846661971, "ann_vol": 0.14270245171549162, "sharpe": 0.7761178708258307, "sharpe_excess": 0.6683511792371386, "max_drawdown": -0.32706002512993826, "total_return": 2.684957816995651, "turnover": 1.8739179634962588, "n_trades": 1685}
BENCHMARK FULL: {"cagr": 0.12650858112661623, "ann_vol": 0.1867762949053244, "sharpe": 0.731765037048507, "sharpe_excess": 0.6494711744958339, "max_drawdown": -0.39185300551413127, "total_return": 3.6915546743487404, "turnover": 0.47218421276727207, "n_trades": 4992}
PARAM_COMBOS_TRIED: 7
```

策略和等权基准在 IS、OOS、全样本的八项指标均与 `RESULTS_JSON` 和回测记录完全一致。六组 IS 变体也一致。策略的 1,357 笔 IS 成交和 328 笔 OOS 成交合为 1,685 笔，与 `backtest_results.md:9` 一致。每笔计数对应一只 ETF 的名义仓位变动超过开盘组合价值的 `1e-10`，开盘调仓确实改变了模拟持仓和现金（`strategy.py:235–242`、`strategy.py:250–264`）。成交笔数不是调仓日数。依据 `backtest_results.md:19–34` 和官方日志第 5–20 行。

## 主要问题

1. **严重度：高｜资产池存在明确的幸存者偏差。** 32 只 ETF 事后按长期存续固定，退市和清盘基金未进入候选集。等权基准采用同一资产池，只能用于固定池内比较。README 已披露。当前结论适用于该固定池的研究回测，不能把 OOS 当作含历史退市标的的独立检验。（`config.yaml:2–35`、`README.md:22`、`README.md:49–50`、`strategy.py:299–301`、`strategy.py:333–337`）
2. **严重度：中｜XLF 的实物分配由供应商复权近似。** 2016-09-19 除权的是 XLRE 份额分配。缓存当日将事件列作 `Stock Splits=1.231`，现金分红和资本利得字段均为零。程序沿用复权价格，只为现金字段建账，因此没有单列 XLRE 份额或模拟其变现。该近似进入协方差输入，也进入等权基准持有 XLF 时的估值。README 的拆股与现金分配说明未交代这类事件，影响方向和幅度未另行测算。（`data_cache/yahoo_ecf5537ce2141e0a.csv:1694`、`strategy.py:113–133`、`strategy.py:250–260`、`README.md:25`、`README.md:43`）[基金招募说明书补充文件](https://www.sec.gov/Archives/edgar/data/1064641/000119312516719418/R3.htm) · [记载除权日的 SEC 申报文件](https://www.sec.gov/Archives/edgar/data/312070/000095010316018385/dp70828_424b2-961ms.htm)
3. **严重度：中｜成交与资金时点采用理想化假设。** 买卖都按成交名义金额扣 2 bps 佣金及 5 bps 滑点，扣费进入资金约束，披露和代码一致。滑点用现金成本建模。策略假定可以按同一开盘价定量并全部成交，允许碎股，未模拟开盘深度、冲击或部分成交。普通现金分配在除息日收盘记为可用资金，早于实际支付日。README 已披露这些限制。（`config.yaml:43–46`、`strategy.py:220–242`、`strategy.py:250–259`、`README.md:24–25`、`README.md:52`）
4. **严重度：中｜OOS 是回顾性时间切分。** 六个敏感性变体使用截断到 2023-06-30 的行情。正式模型使用配置中的固定参数滚动估计，代码没有按 OOS 指标选参。OOS 自 2023-07-03 起，延续 IS 的仓位、现金和可用历史。现有材料无法证明配置和分界在查看结果前锁定。官方 OOS 的波动和最大回撤低于等权基准，CAGR、Sharpe 和超额 Sharpe 均落后。（`config.yaml:39–59`、`strategy.py:100–105`、`strategy.py:290–295`、`strategy.py:311–337`、`README.md:23`、`README.md:44–50`、`backtest_results.md:28–29`）
5. **严重度：低｜与论文的实现边界已披露。** 论文研究已知总体矩阵时固定特征向量的 KL 与 Frobenius oracle。这里对滚动历史收益做 Student-t EM 拟合及 Marchenko–Pastur 谱裁剪，然后求受限最低方差权重。README 如实说明了工程改编及未复现的论文实验。另有一条 pandas `float_precision` 弃用警告，官方运行退出码为 0。（`strategy.py:47`、`strategy.py:137–192`、`README.md:7–11`、`README.md:49–51`、`backtest_results.md:6`、`backtest_results.md:15–16`）[论文 arXiv v2，第 2–5 页](https://arxiv.org/pdf/2304.14098v2)

## 数据与滞后

- 唯一行情来源为 yfinance 获取的 Yahoo Finance 免费公开日线与公司行动，或同接口落盘的本地快照。下载对象为配置中的美国 ETF 与 BIL。执行路径无付费接口、CRSP／WRDS／PERMNO、加密货币数据抓取、券商接口或真实下单代码。缓存抓取时间与官方日志一致。（`strategy.py:32–69`、`strategy.py:298–324`、`config.yaml:2–36`、`data_cache/yahoo_ecf5537ce2141e0a.csv:1`、`backtest_results.md:17–18`）[Yahoo Finance](https://finance.yahoo.com/)
- `auto_adjust=False`，模型读取 `Open`、`Close` 及除息日分配，收益为当日收盘价加每单位分配后除以前收盘价再减一。BIL 仅用于事后超额 Sharpe。信号用月末收盘及此前数据，默认在下一交易日开盘成交。（`strategy.py:51–54`、`strategy.py:108–134`、`strategy.py:195–216`、`strategy.py:254–260`、`strategy.py:272–286`、`config.yaml:43`）

## 第二遍：滞后与幸存者偏差

- **时序。** 复读执行路径，滚动片段的右端为 `signal_index + 1`（切片右端不含），所以最后一笔输入收益属于信号日。成交下标为 `signal_index + lag`，配置为 1，入口拒绝低于 1 的滞后。权重只用历史收益估计，未使用未来收益标签、全期变换或同日收盘成交。报价缺项在现有日期行上会报错，未见前填、后填或用别日的报价成交。月末通过相邻报价行的月份变化识别，整日漏报时缺少交易所日历校验。（`strategy.py:108–129`、`strategy.py:195–216`、`strategy.py:245–261`、`strategy.py:304–310`、`config.yaml:43`）
- **发布时间。** 无财报、宏观数据或指数成分公告输入。信号假定信号日收盘价及已发生的分配事件在下一开盘前可取得。当天分配即使在循环中先算，也要在开盘成交后才记入现金。Yahoo 快照为事后抓取，未存逐条发布时间或历史版本，无法逐条确认当时可见的公司行动金额及后续订正。普通拆股采用一致的复权单位，在允许碎股时，同一标的历史单位的等比例换算不改变名义金额。XLF 特殊分配的局限见上。（`strategy.py:42–54`、`strategy.py:113–133`、`strategy.py:250–260`、`README.md:41–43`、`README.md:53`）
- **成立、退出和成分。** 缓存中所列 ETF 自首条预热行情起均有完整的正开收盘报价，未见成立前补价。代码直接使用现成 ETF 的历史报价，无按今天的指数成分反建历史组合的路径。没有历史退市、清盘和退出规则，报价不完整时会中止。以事后存续为前提固定名单，无法在起点按同一规则实时重建。（`config.yaml:2–42`、`strategy.py:108–122`、`strategy.py:299–324`、`README.md:22`、`README.md:49`）

## 成交数量检查

**PASS。** 成交侧只传入 `market.opens[day]`、旧仓、现有现金及滞后权重。旧仓按该开盘价折算名义金额，据此求扣费后的剩余资金和各标的目标名义金额。目标份额等于目标金额除以该开盘价，成交数量为目标份额与旧仓份额之差。成交日收盘价只在调仓后用于计算日终净值，并可成为以后信号的历史输入。成交日的分配也要在调仓后才进入现金。份额、名义金额和扣费余量均未读取成交日收盘价或其后价格。（`strategy.py:220–242`、`strategy.py:250–261`）

## 参数敏感性

- **主参数。** 月度调仓、估计窗口 252 个交易日、Student-t 自由度 6、Marchenko–Pastur 谱上沿 `(1 + sqrt(N / (T - 1)))²`、单只权重上限 15%、滞后 1 个交易日、佣金 2 bps、滑点 5 bps，以及固定 ETF 池。窗口 (T) 和资产数 (N) 共同影响谱上沿，临界特征值跨过上沿会改变被合并的集合。（`config.yaml:2–59`、`strategy.py:137–192`、`strategy.py:195–216`）
- **窗口和自由度。** 官方 IS 默认 Sharpe 为 0.7599。窗口 210 与 294 的 Sharpe 分别为 0.7650、0.7552，年化双边换手分别为 2.1493、1.8463，默认换手为 1.9156。自由度 4.5 与 8 的 Sharpe 分别为 0.7598、0.7617。局部改动下风险调整收益接近，换手对窗口更敏感。（官方日志第 5–8、12 行）
- **成本和估计器。** 佣金和滑点翻倍后，IS CAGR 从 10.66% 降至 10.51%，Sharpe 降至 0.7508。普通样本协方差的 IS Sharpe 为 0.7599（四舍五入后与默认相同），年化双边换手为 2.1003。替换同时移除了 Student-t 拟合与裁剪，现有证据无法分辨两步各自的贡献，也无法据此认定默认模型有稳健的 Sharpe 增益。（官方日志第 9–12 行，`strategy.py:210–216`）
- 六个变体均限于 IS。权重上限、开盘滞后、调仓频率、ETF 池及参数交互未有敏感性结果。敏感性判断仅依据官方日志、配置和代码。本会话未做新探测、未改参数，也未按 OOS 表现择参。（`config.yaml:43–59`、`strategy.py:326–337`、官方日志第 5–12、18 行）

## 建议

1. 在结果旁明确标注事后固定池和回顾性 OOS。若需评价资产池规则，使用历史时点可知的基金名单、成立与清盘规则，并在观察新样本前固定规则。
2. 补充 XLF 事件的会计口径，核对实物分配的应收份额、可用日期与变现规则。现金分配可分别记录除息应收和到账可用资金，并用交易所日历检查整日缺报。
3. 后续若需判断模型增益，可只在 IS 分别比较 Student-t 拟合与谱裁剪，并检验单只上限和成交假设。保留等权和样本协方差对照，记录行情快照哈希。
